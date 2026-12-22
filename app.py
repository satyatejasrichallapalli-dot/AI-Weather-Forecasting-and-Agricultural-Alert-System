"""Farm  Weather Alert — Andhra Pradesh Telugu-first agricultural alert web app."""
from __future__ import annotations

import json
import logging
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import requests
from flask import Flask, jsonify, render_template, request

from advice import CROPS, STAGES, alerts_for, day_severity, enrich_agri, stage_care
from ap_districts import AP_DISTRICTS, lookup_ap_district
from open_meteo import WMO_CODES, OpenMeteoClient, WeatherAPIError, translate_sky_te
from services import ai_advice, compute_source_agreement, weatherapi_bundle

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

PLACES_URL = (
    "https://raw.githubusercontent.com/KTBsomen/Indian-state-district-json/"
    "main/india-states-districts-latest.json"
)
ACCURACY_PATH = Path(__file__).parent / "accuracy_stats.json"


@lru_cache(maxsize=1)
def state_list():
    ap_names = sorted(AP_DISTRICTS.keys())
    try:
        reply = requests.get(PLACES_URL, timeout=8)
        reply.raise_for_status()
        mapping = {row["state"]: sorted(row["districts"]) for row in reply.json()}
        # Always guarantee our verified 28 AP districts are present
        mapping["Andhra Pradesh"] = ap_names
        return mapping
    except (requests.RequestException, ValueError, KeyError) as exc:
        logger.warning("Using offline AP district list fallback: %s", exc)
        return {"Andhra Pradesh": ap_names}


@app.get("/api/places")
def api_places():
    return jsonify(
        states=state_list(),
        ap_meta={
            name: {"te": info["te"], "hq": info["hq"], "hq_te": info["hq_te"], "zone": info["zone"], "zone_te": info["zone_te"]}
            for name, info in AP_DISTRICTS.items()
        },
    )


@app.get("/api/accuracy")
def api_accuracy():
    if ACCURACY_PATH.exists():
        try:
            return jsonify(json.loads(ACCURACY_PATH.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
    return jsonify(available=False)


def same(a: str, b: str) -> bool:
    clean = lambda x: "".join(c for c in x.lower().replace("&", "and") if c.isalpha())
    return clean(a) == clean(b)


@app.get("/")
def home():
    crops_meta = [
        {"key": k, "te": v["te"], "icon": v["icon"]}
        for k, v in CROPS.items()
    ]
    stages_meta = [
        {"key": k, "en": v["en"], "te": v["te"], "emoji": v["emoji"]}
        for k, v in STAGES.items()
    ]
    return render_template("index.html", crops=crops_meta, stages=stages_meta)


def resolve_location(place: str, district: str, state: str):
    """Return (lat, lon, display_en, display_te, zone_en, zone_te, note_te) or None."""
    is_ap = same(state, "Andhra Pradesh") or not state
    typed_village = bool(place and not same(place, district))

    # 1. If user chose an AP district directly (no custom village), use exact verified HQ coords!
    if is_ap and not typed_village:
        match = lookup_ap_district(district or place)
        if match:
            d_name, info = match
            disp_name = "NTR" if d_name == "Ntr" else d_name
            return (
                info["lat"], info["lon"],
                f"{info['hq']} ({disp_name}), Andhra Pradesh",
                f"{info['hq_te']} ({info['te']} జిల్లా), ఆంధ్రప్రదేశ్",
                info["zone"], info["zone_te"], "",
            )

    # 2. Check if typed place itself matches an AP district name or alias
    if is_ap and place:
        direct = lookup_ap_district(place)
        if direct:
            d_name, info = direct
            return (
                info["lat"], info["lon"],
                f"{info['hq']} ({d_name}), Andhra Pradesh",
                f"{info['hq_te']} ({info['te']} జిల్లా), ఆంధ్రప్రదేశ్",
                info["zone"], info["zone_te"], "",
            )

    # 3. Geocode typed village/town via OpenMeteoClient (cached with retries!)
    client = OpenMeteoClient()
    query = place or district
    results = []
    if query:
        try:
            results = client.geocode_india(query, count=20)
        except WeatherAPIError as exc:
            logger.warning("Geocoding failed for '%s': %s", query, exc)

    if state and results:
        filtered = [r for r in results if same(r.get("admin1", ""), state)]
        if filtered:
            results = filtered

    if results:
        spot = results[0]
        zone_en, zone_te = "", ""
        if is_ap:
            ap_m = lookup_ap_district(district)
            if ap_m:
                zone_en, zone_te = ap_m[1]["zone"], ap_m[1]["zone_te"]
        label = f"{spot['name']}, {spot.get('admin1', '')}".strip(", ")
        return (spot["latitude"], spot["longitude"], label, label, zone_en, zone_te, "")

    # 4. Graceful AP fallback to selected district HQ if a small village wasn't in geocoder
    if is_ap and district:
        ap_m = lookup_ap_district(district)
        if ap_m:
            d_name, info = ap_m
            return (
                info["lat"], info["lon"],
                f"{info['hq']} ({d_name}), Andhra Pradesh",
                f"{info['hq_te']} ({info['te']} జిల్లా), ఆంధ్రప్రదేశ్",
                info["zone"], info["zone_te"],
                f"'{place}' ఖచ్చితమైన లొకేషన్ దొరకలేదు — సమీప {info['hq_te']} డేటా చూపుతున్నాం.",
            )
    return None


def _build_open_meteo_payload(om_data: dict):
    """Normalize Open-Meteo 7-day data into the same structure used by weatherapi_bundle."""
    cur = dict(om_data.get("current") or {})
    wcode = cur.get("weather_code")
    sky_en = WMO_CODES.get(wcode, "")
    now = {
        "time": cur.get("time", ""),
        "temperature_2m": cur.get("temperature_2m"),
        "relative_humidity_2m": cur.get("relative_humidity_2m"),
        "precipitation": cur.get("precipitation", 0),
        "wind_speed_10m": cur.get("wind_speed_10m"),
        "sky": sky_en,
        "sky_te": translate_sky_te(sky_en, wcode),
        "code": wcode,
    }

    d_raw = om_data.get("daily") or {}
    h_raw = om_data.get("hourly") or {}
    cur_hour = str(cur.get("time", ""))[:13]
    hourly_24h = []
    h_times = h_raw.get("time") or []
    start_i = 0
    for i, t in enumerate(h_times):
        if str(t)[:13] >= cur_hour:
            start_i = i
            break
    for i in range(start_i, min(start_i + 24, len(h_times))):
        wind = (h_raw.get("wind_speed_10m") or [0])[i] or 0
        rain_p = (h_raw.get("precipitation_probability") or [0])[i] or 0
        hum = (h_raw.get("relative_humidity_2m") or [0])[i] or 0
        hc = (h_raw.get("weather_code") or [None])[i]
        if rain_p >= 45 or wind >= 20 or hc in (95, 96, 99):
            spray_s, reason = "poor", "rain" if rain_p >= 45 else "high_wind"
        elif hum >= 88 or wind >= 14:
            spray_s, reason = "marginal", "high_humidity" if hum >= 88 else "high_wind"
        else:
            spray_s, reason = "good", ""
        hourly_24h.append({
            "time": h_times[i],
            "label": str(h_times[i])[-5:],
            "temp": (h_raw.get("temperature_2m") or [None])[i],
            "rain_chance": rain_p,
            "rain_mm": (h_raw.get("precipitation") or [0])[i] or 0,
            "humidity": hum,
            "wind": wind,
            "sky": WMO_CODES.get(hc, ""),
            "spray": spray_s,
            "spray_reason": reason,
        })

    times = d_raw.get("time") or []
    codes = d_raw.get("weather_code") or [None] * len(times)
    et0s = d_raw.get("et0_fao_evapotranspiration") or [None] * len(times)
    rains = d_raw.get("precipitation_sum") or [0] * len(times)
    hums = d_raw.get("relative_humidity_2m_mean") or [None] * len(times)

    daily = {
        "time": times,
        "temperature_2m_max": d_raw.get("temperature_2m_max") or [None] * len(times),
        "temperature_2m_min": d_raw.get("temperature_2m_min") or [None] * len(times),
        "precipitation_probability_max": d_raw.get("precipitation_probability_max") or [0] * len(times),
        "precipitation_sum": rains,
        "wind_speed_10m_max": d_raw.get("wind_speed_10m_max") or [0] * len(times),
        "humidity_mean": hums,
        "sky": [WMO_CODES.get(c, "") for c in codes],
        "has_thunder": [c in (95, 96, 99) for c in codes],
        "uv": [None] * len(times),
        "agri": [
            {
                "et0_mm": et0s[i],
                "is_crop_native": False,
                "leaf_wet_hours": 8 if (hums[i] or 0) >= 85 else (4 if (hums[i] or 0) >= 75 else 1),
                "spray_window": {},
            }
            for i in range(len(times))
        ],
    }
    return {
        "source": "Open-Meteo",
        "now": now,
        "daily": daily,
        "hourly_24h": hourly_24h,
        "official_alerts": [],
        "astro": {},
    }


def fetch_forecast(lat: float, lon: float, crop: str):
    """Fetch WeatherAPI (forecast + agriculture) AND Open-Meteo cross-check."""
    wapi = weatherapi_bundle(lat, lon, crop=crop, days=7)
    om_raw = None
    try:
        om_raw = OpenMeteoClient().forecast(lat, lon, days=7)
    except WeatherAPIError as exc:
        logger.warning("Open-Meteo fetch failed: %s", exc)

    if wapi:
        wapi["now"]["sky_te"] = translate_sky_te(wapi["now"].get("sky", ""))
        om_daily = om_raw.get("daily") if om_raw else None
        confidence = compute_source_agreement(wapi["daily"], om_daily)
        return wapi, confidence

    if om_raw:
        om_bundle = _build_open_meteo_payload(om_raw)
        confidence = {
            "level": "medium",
            "score_pct": 76,
            "label_en": "Single source (Open-Meteo)",
            "label_te": "ఒకే మూలం (Open-Meteo)",
            "sources": ["Open-Meteo"],
        }
        return om_bundle, confidence

    raise requests.RequestException("Both weather providers unavailable.")


def sample_forecast():
    """Realistic 7-day AP storm + heat + fungal-risk demo scenario for hackathon pitches."""
    today = date.today()
    dates = [str(today + timedelta(days=i)) for i in range(7)]
    bundle = {
        "source": "Demo storm scenario (sample data)",
        "now": {
            "time": f"{today} 16:30",
            "temperature_2m": 31.5,
            "feelslike_c": 35.0,
            "relative_humidity_2m": 82,
            "precipitation": 2.4,
            "wind_speed_10m": 22.0,
            "uv": 5,
            "sky": "Partly cloudy",
            "sky_te": "పాక్షికంగా మేఘావృతం",
        },
        "astro": {"sunrise": "06:28 AM", "sunset": "05:44 PM", "moon_phase": "Waxing Gibbous"},
        "official_alerts": [
            {
                "headline": "Sample Advisory: Depression forming over Bay of Bengal — heavy rain expected tomorrow.",
                "event": "Demo Storm Watch",
                "severity": "Orange",
                "desc": "This is sample demo data showing how severe alerts appear to farmers.",
            }
        ],
        "daily": {
            "time": dates,
            "temperature_2m_max": [32, 28, 30, 34, 38, 41, 35],
            "temperature_2m_min": [24, 23, 23, 24, 26, 28, 25],
            "precipitation_probability_max": [48, 92, 75, 25, 10, 5, 15],
            "precipitation_sum": [6.0, 68.5, 26.0, 1.5, 0.0, 0.0, 0.0],
            "wind_speed_10m_max": [22, 52, 36, 16, 12, 14, 15],
            "humidity_mean": [82, 92, 86, 70, 58, 45, 62],
            "sky": ["Light rain", "Heavy rain & thunder", "Moderate rain", "Partly cloudy", "Sunny", "Hot & sunny", "Clear"],
            "has_thunder": [False, True, False, False, False, False, False],
            "uv": [5, 2, 4, 7, 9, 10, 8],
            "agri": [
                {"et0_mm": 3.4, "etc_mm": 3.9, "water_balance_mm": 2.1, "heat_stress_hours": 0, "leaf_wet_hours": 8, "disease_risk": "moderate", "smith_period": 0, "spray_good_hours": 4, "is_crop_native": True, "spray_window": {"best_window_en": "06:00–09:00", "best_window_te": "06:00–09:00 గంటల మధ్య"}},
                {"et0_mm": 1.9, "etc_mm": 2.2, "water_balance_mm": 66.3, "heat_stress_hours": 0, "leaf_wet_hours": 18, "disease_risk": "high", "smith_period": 1, "spray_good_hours": 0, "is_crop_native": True, "spray_window": {"best_window_en": "", "best_window_te": "", "top_reason": "rain", "top_reason_te": "వర్షం"}},
                {"et0_mm": 2.5, "etc_mm": 2.9, "water_balance_mm": 23.1, "heat_stress_hours": 0, "leaf_wet_hours": 14, "disease_risk": "high", "smith_period": 1, "spray_good_hours": 0, "is_crop_native": True, "spray_window": {"best_window_en": "", "best_window_te": "", "top_reason": "high_wind", "top_reason_te": "బలమైన గాలి"}},
                {"et0_mm": 4.2, "etc_mm": 4.8, "water_balance_mm": -3.3, "heat_stress_hours": 0, "leaf_wet_hours": 6, "disease_risk": "moderate", "smith_period": 0, "spray_good_hours": 10, "is_crop_native": True, "spray_window": {"best_window_en": "06:00–11:00", "best_window_te": "06:00–11:00 గంటల మధ్య"}},
                {"et0_mm": 5.4, "etc_mm": 6.2, "water_balance_mm": -6.2, "heat_stress_hours": 4, "leaf_wet_hours": 2, "disease_risk": "low", "smith_period": 0, "spray_good_hours": 8, "is_crop_native": True, "spray_window": {"best_window_en": "06:00–09:00", "best_window_te": "06:00–09:00 గంటల మధ్య"}},
                {"et0_mm": 6.3, "etc_mm": 7.2, "water_balance_mm": -7.2, "heat_stress_hours": 7, "leaf_wet_hours": 0, "disease_risk": "low", "smith_period": 0, "spray_good_hours": 5, "is_crop_native": True, "spray_window": {"best_window_en": "05:30–08:00", "best_window_te": "05:30–08:00 గంటల మధ్య"}},
                {"et0_mm": 4.8, "etc_mm": 5.5, "water_balance_mm": -5.5, "heat_stress_hours": 1, "leaf_wet_hours": 3, "disease_risk": "low", "smith_period": 0, "spray_good_hours": 12, "is_crop_native": True, "spray_window": {"best_window_en": "06:00–11:00", "best_window_te": "06:00–11:00 గంటల మధ్య"}},
            ],
        },
        "hourly_24h": [
            {
                "label": f"{(16 + i) % 24:02d}:00",
                "temp": round(31 - (i if i < 10 else 18 - i) * 0.6, 1),
                "rain_chance": min(95, 25 + i * 5) if i < 14 else max(30, 95 - (i - 14) * 6),
                "rain_mm": round(max(0, (i - 5) * 0.9), 1) if 5 <= i <= 16 else 0.0,
                "wind": 18 + (i * 2 if i < 12 else (24 - i) * 2),
                "humidity": min(96, 78 + i),
                "spray": "good" if i < 2 else ("marginal" if i < 5 else "poor"),
                "spray_reason": "" if i < 2 else ("high_humidity" if i < 5 else "rain"),
            }
            for i in range(16)
        ],
    }
    confidence = {
        "level": "high",
        "score_pct": 89,
        "label_en": "Demo mode: sample storm + heatwave week (89% agreement)",
        "label_te": "నమూనా డెమో మోడ్: తుఫాను + వడగాల్పు వారం (89% విశ్వసనీయత)",
        "sources": ["Sample Data (Demo)"],
    }
    return bundle, confidence


@app.get("/api/alerts")
def api_alerts():
    place = request.args.get("place", "").strip()
    district = request.args.get("district", "").strip()
    state = request.args.get("state", "Andhra Pradesh").strip()
    crop = request.args.get("crop", "Paddy").strip()
    stage = request.args.get("stage", "vegetative").strip()
    lang = request.args.get("lang", "Telugu").strip()
    if lang not in ("Telugu", "English", "Bilingual", "Hindi", "Tamil", "Kannada", "Malayalam"):
        lang = "Telugu"
    if stage not in STAGES:
        stage = "vegetative"
    demo = request.args.get("demo") == "1"

    if crop not in CROPS:
        return jsonify(error="Choose a crop from the list. / జాబితా నుండి పంటను ఎంచుకోండి."), 400
    if not demo and not (place or district):
        return jsonify(error="Choose a district or type a village. / జిల్లాను ఎంచుకోండి లేదా గ్రామం పేరు టైప్ చేయండి."), 400
    if not demo and len(place) > 60:
        return jsonify(error="Village name is too long. / గ్రామం పేరు చాలా పొడవుగా ఉంది."), 400

    note_te = ""
    zone_en, zone_te = "", ""
    if demo:
        name_en = "Vijayawada (NTR) — Sample Storm Week"
        name_te = "విజయవాడ (ఎన్టీఆర్ జిల్లా) — నమూనా తుఫాను వారం"
        zone_en, zone_te = "Krishna Zone", "కృష్ణా మండలం"
        bundle, confidence = sample_forecast()
    else:
        resolved = resolve_location(place, district, state)
        if not resolved:
            return jsonify(error="Place not found in that state. / ఆ రాష్ట్రంలో ఆ ప్రాంతం దొరకలేదు."), 404
        lat, lon, name_en, name_te, zone_en, zone_te, note_te = resolved
        try:
            bundle, confidence = fetch_forecast(lat, lon, crop)
        except requests.RequestException:
            return jsonify(error="Could not load forecast right now. Try Demo mode. / వాతావరణ డేటా రాలేదు. నమూనా డెమో బటన్ నొక్కండి."), 502

    daily = bundle["daily"]
    days = []
    for i, day_str in enumerate(daily["time"]):
        temp = daily["temperature_2m_max"][i]
        tmin = (daily.get("temperature_2m_min") or [None] * len(daily["time"]))[i]
        chance = daily["precipitation_probability_max"][i]
        rain = daily["precipitation_sum"][i]
        wind = daily["wind_speed_10m_max"][i]
        hum = (daily.get("humidity_mean") or [None] * len(daily["time"]))[i]
        sky = (daily.get("sky") or [""] * len(daily["time"]))[i]
        thunder = (daily.get("has_thunder") or [False] * len(daily["time"]))[i]
        uv = (daily.get("uv") or [None] * len(daily["time"]))[i]
        raw_ag = (daily.get("agri") or [{}] * len(daily["time"]))[i]

        ag = enrich_agri(crop, stage, temp, rain, hum, raw_ag)
        d_alerts = alerts_for(crop, stage, temp, chance, rain, wind, thunder, hum, ag)
        days.append({
            "date": day_str,
            "temp": temp,
            "temp_min": tmin,
            "chance": chance,
            "rain": rain,
            "wind": wind,
            "humidity": hum,
            "sky": sky,
            "sky_te": translate_sky_te(sky),
            "has_thunder": thunder,
            "uv": uv,
            "agri": ag,
            "severity": day_severity(d_alerts),
            "alerts": d_alerts,
        })

    care = stage_care(crop, stage)
    ai_lang = "Telugu" if lang in ("Telugu", "Bilingual", "English") else lang
    ai_out = None if demo else ai_advice(name_en, crop, STAGES[stage]["en"], zone_en, bundle["now"], days, confidence, ai_lang)

    return jsonify(
        place=name_en,
        place_te=name_te,
        zone_en=zone_en,
        zone_te=zone_te,
        note_te=note_te,
        demo=demo,
        source=bundle["source"],
        confidence=confidence,
        now=bundle["now"],
        astro=bundle.get("astro", {}),
        official_alerts=bundle.get("official_alerts", []),
        hourly_24h=bundle.get("hourly_24h", []),
        days=days,
        crop=crop,
        crop_te=CROPS[crop]["te"],
        crop_icon=CROPS[crop]["icon"],
        stage=stage,
        stage_en=STAGES[stage]["en"],
        stage_te=STAGES[stage]["te"],
        care=care,
        ai=ai_out,
    )


if __name__ == "__main__":
    app.run(debug=True)
