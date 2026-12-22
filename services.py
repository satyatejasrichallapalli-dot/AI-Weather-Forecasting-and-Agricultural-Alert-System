"""WeatherAPI.com (forecast + agriculture), Open-Meteo cross-check, and Gemini AI advice."""
from __future__ import annotations

import json
import logging
import os
import time
from typing import Any

import requests

logger = logging.getLogger(__name__)

# Load .env automatically if present (never hardcode keys in Python files)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())

# In-memory TTL cache to avoid burning free API quotas during demos
_CACHE: dict[str, tuple[float, Any]] = {}
_CACHE_TTL = 600  # 10 minutes

# Supported values in WeatherAPI agriculture.json
WEATHERAPI_CROP_MAP = {
    "Paddy": "rice",
    "Cotton": "cotton",
    "Maize": "maize",
    "Tomato": "tomato",
    "Sunflower": "sunflower",
    "Chilli": "none",
    "Groundnut": "none",
    "Sugarcane": "none",
}

SPRAY_REASON_TE = {
    "high_humidity": "అధిక తేమ",
    "high_wind": "బలమైన గాలి",
    "wind": "బలమైన గాలి",
    "rain": "వర్షం",
    "precipitation": "వర్షం",
    "high_temp": "అధిక ఉష్ణోగ్రత",
    "high_delta_t": "ఎక్కువ వేడి/తేమ తేడా",
    "low_delta_t": "తక్కువ బాష్పీభవన రేటు",
    "dew": "మంచు తడి",
    "inversion": "గాలి నిశ్చల స్థితి",
}


def _cache_get(key: str):
    item = _CACHE.get(key)
    if item and time.time() - item[0] <= _CACHE_TTL:
        return item[1]
    return None


def _cache_set(key: str, val: Any):
    if len(_CACHE) > 200:
        _CACHE.clear()
    _CACHE[key] = (time.time(), val)


def _extract_spray_windows(hours: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize best daytime spraying windows (05:00-19:00) from hourly spray data."""
    good_hours = []
    marginal_reasons: dict[str, int] = {}
    for h in hours or []:
        t = str(h.get("time", ""))
        hh_str = t[-5:-3] if len(t) >= 5 else ""
        if not hh_str.isdigit():
            continue
        hh = int(hh_str)
        status = (h.get("spray") or "").lower()
        if status == "good" and 6 <= hh <= 17:
            good_hours.append(hh)
        elif status in ("marginal", "poor", "bad") and 6 <= hh <= 18:
            reason = str(h.get("spray_reason") or "").lower()
            if reason and reason != "none":
                marginal_reasons[reason] = marginal_reasons.get(reason, 0) + 1

    # Collapse consecutive hours into readable intervals
    windows = []
    if good_hours:
        start = prev = good_hours[0]
        for hh in good_hours[1:]:
            if hh == prev + 1:
                prev = hh
            else:
                windows.append((start, prev + 1))
                start = prev = hh
        windows.append((start, prev + 1))

    # Pick the best (longest) daytime window
    best_en = ""
    best_te = ""
    if windows:
        s, e = max(windows, key=lambda w: w[1] - w[0])
        best_en = f"{s:02d}:00–{e:02d}:00"
        best_te = f"{s:02d}:00–{e:02d}:00 గంటల మధ్య"

    top_reason = max(marginal_reasons, key=marginal_reasons.get) if marginal_reasons else ""
    top_reason_te = SPRAY_REASON_TE.get(top_reason, top_reason.replace("_", " "))
    return {
        "best_window_en": best_en,
        "best_window_te": best_te,
        "daytime_good_hours": len(good_hours),
        "top_reason": top_reason.replace("_", " "),
        "top_reason_te": top_reason_te,
    }


def _is_thunder_code(code: int | None) -> bool:
    return code in {1087, 1273, 1276, 1279, 1282}


def weatherapi_bundle(lat: float, lon: float, crop: str = "Paddy", days: int = 7):
    """Fetch both forecast.json and agriculture.json from WeatherAPI.com.

    Returns dict {daily, now, hourly_24h, official_alerts, astro, agri_meta} or None.
    """
    key = os.environ.get("WEATHERAPI_KEY", "").strip()
    if not key:
        return None
    agri_crop = WEATHERAPI_CROP_MAP.get(crop, "none")
    cache_key = f"wapi:{round(lat, 2)}:{round(lon, 2)}:{agri_crop}:{days}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    try:
        r_fc = requests.get(
            "https://api.weatherapi.com/v1/forecast.json",
            params={"key": key, "q": f"{lat},{lon}", "days": days, "alerts": "yes", "aqi": "no"},
            timeout=12,
        )
        r_fc.raise_for_status()
        fc = r_fc.json()
    except (requests.RequestException, ValueError) as exc:
        logger.warning("WeatherAPI forecast.json failed: %s", exc)
        return None

    agri_days_map: dict[str, dict[str, Any]] = {}
    agri_crop_meta: dict[str, Any] = {}
    try:
        r_ag = requests.get(
            "https://api.weatherapi.com/v1/agriculture.json",
            params={"key": key, "q": f"{lat},{lon}", "days": days, "crop": agri_crop},
            timeout=12,
        )
        r_ag.raise_for_status()
        ag = r_ag.json()
        agri_crop_meta = ag.get("crop") or {}
        for item in ag.get("forecast", {}).get("forecastday", []):
            agri_days_map[item["date"]] = item
    except (requests.RequestException, ValueError) as exc:
        logger.warning("WeatherAPI agriculture.json failed (continuing with forecast.json): %s", exc)

    cur = fc.get("current", {})
    cur_cond = cur.get("condition") or {}
    f_days = fc.get("forecast", {}).get("forecastday", [])

    # Build 24-hour upcoming strip from today + tomorrow hourly arrays
    localtime_str = fc.get("location", {}).get("localtime", "")
    cur_hour_prefix = localtime_str[:13] if len(localtime_str) >= 13 else ""
    flat_hours = []
    for d in f_days[:2]:
        ag_hours = {h["time"]: h for h in agri_days_map.get(d["date"], {}).get("hour", [])}
        for h in d.get("hour", []):
            ag_h = ag_hours.get(h["time"], {})
            flat_hours.append({
                "time": h.get("time", ""),
                "label": h.get("time", "")[-5:],
                "temp": h.get("temp_c"),
                "rain_chance": h.get("chance_of_rain", 0),
                "rain_mm": h.get("precip_mm", 0),
                "humidity": h.get("humidity"),
                "wind": h.get("wind_kph"),
                "sky": (h.get("condition") or {}).get("text", ""),
                "code": (h.get("condition") or {}).get("code"),
                "spray": ag_h.get("spray", ""),
                "spray_reason": ag_h.get("spray_reason", ""),
                "delta_t": ag_h.get("delta_t"),
                "leaf_wet": ag_h.get("leaf_wet", 0),
            })

    start_idx = 0
    if cur_hour_prefix:
        for i, h in enumerate(flat_hours):
            if h["time"][:13] >= cur_hour_prefix:
                start_idx = i
                break
    hourly_24h = flat_hours[start_idx:start_idx + 24]

    daily = {
        "time": [],
        "temperature_2m_max": [],
        "temperature_2m_min": [],
        "precipitation_probability_max": [],
        "precipitation_sum": [],
        "wind_speed_10m_max": [],
        "humidity_mean": [],
        "sky": [],
        "has_thunder": [],
        "agri": [],
        "uv": [],
    }
    for d in f_days:
        dt = d["date"]
        day = d["day"]
        cond = day.get("condition") or {}
        ag_entry = agri_days_map.get(dt, {})
        ag_day = ag_entry.get("day") or {}
        spray_summary = _extract_spray_windows(ag_entry.get("hour", []))
        has_thunder = _is_thunder_code(cond.get("code")) or any(
            _is_thunder_code((h.get("condition") or {}).get("code")) for h in d.get("hour", [])
        )
        daily["time"].append(dt)
        daily["temperature_2m_max"].append(day.get("maxtemp_c"))
        daily["temperature_2m_min"].append(day.get("mintemp_c"))
        daily["precipitation_probability_max"].append(day.get("daily_chance_of_rain", 0))
        daily["precipitation_sum"].append(day.get("totalprecip_mm", 0))
        daily["wind_speed_10m_max"].append(day.get("maxwind_kph", 0))
        daily["humidity_mean"].append(day.get("avghumidity"))
        daily["sky"].append(cond.get("text", ""))
        daily["has_thunder"].append(has_thunder)
        daily["uv"].append(day.get("uv"))
        daily["agri"].append({
            "gdd": ag_day.get("gdd"),
            "gdd_cumulative": ag_day.get("gdd_cumulative"),
            "et0_mm": ag_day.get("et0_mm"),
            "etc_mm": ag_day.get("etc_mm"),
            "water_balance_mm": ag_day.get("water_balance_mm"),
            "heat_stress_hours": ag_day.get("heat_stress_hours", 0),
            "chill_hours": ag_day.get("chill_hours", 0),
            "leaf_wet_hours": ag_day.get("leaf_wet_hours", 0),
            "disease_risk": ag_day.get("disease_risk", ""),
            "smith_period": ag_day.get("smith_period", 0),
            "spray_good_hours": ag_day.get("spray_good_hours"),
            "spray_marginal_hours": ag_day.get("spray_marginal_hours"),
            "spray_window": spray_summary,
            "is_crop_native": agri_crop != "none",
        })

    now = {
        "time": cur.get("last_updated") or localtime_str,
        "temperature_2m": cur.get("temp_c"),
        "feelslike_c": cur.get("feelslike_c"),
        "relative_humidity_2m": cur.get("humidity"),
        "precipitation": cur.get("precip_mm"),
        "wind_speed_10m": cur.get("wind_kph"),
        "uv": cur.get("uv"),
        "sky": cur_cond.get("text", ""),
        "code": cur_cond.get("code"),
    }

    astro = f_days[0].get("astro", {}) if f_days else {}
    official_alerts = [
        {
            "headline": a.get("headline", ""),
            "event": a.get("event", ""),
            "severity": a.get("severity", ""),
            "desc": (a.get("desc") or "")[:300],
        }
        for a in (fc.get("alerts", {}).get("alert") or [])
    ]

    result = {
        "source": "WeatherAPI.com + Agriculture API",
        "daily": daily,
        "now": now,
        "hourly_24h": hourly_24h,
        "official_alerts": official_alerts,
        "astro": {
            "sunrise": astro.get("sunrise", ""),
            "sunset": astro.get("sunset", ""),
            "moon_phase": astro.get("moon_phase", ""),
        },
        "agri_meta": agri_crop_meta,
    }
    _cache_set(cache_key, result)
    return result


def compute_source_agreement(primary_daily: dict[str, Any], secondary_daily: dict[str, Any] | None):
    """Compare WeatherAPI and Open-Meteo across the next 3 days to estimate confidence."""
    if not secondary_daily:
        return {
            "level": "medium",
            "score_pct": 75,
            "label_en": "Single source (Open-Meteo unavailable)",
            "label_te": "ఒకే మూలం (రెండవ డేటా తాత్కాలికంగా అందుబాటులో లేదు)",
            "sources": ["WeatherAPI.com"],
        }

    sec_map = {}
    for i, dt in enumerate(secondary_daily.get("time", [])):
        sec_map[dt] = {
            "tmax": (secondary_daily.get("temperature_2m_max") or [None])[i],
            "rain": (secondary_daily.get("precipitation_sum") or [None])[i],
        }

    temp_diffs = []
    rain_diffs = []
    rain_agree = 0
    compared = 0
    for i, dt in enumerate(primary_daily.get("time", [])[:3]):
        other = sec_map.get(dt)
        if not other:
            continue
        p_t = primary_daily["temperature_2m_max"][i]
        p_r = primary_daily["precipitation_sum"][i]
        if p_t is not None and other["tmax"] is not None:
            temp_diffs.append(abs(float(p_t) - float(other["tmax"])))
        if p_r is not None and other["rain"] is not None:
            diff = abs(float(p_r) - float(other["rain"]))
            rain_diffs.append(diff)
            if (float(p_r) >= 2.5) == (float(other["rain"]) >= 2.5):
                rain_agree += 1
        compared += 1

    if compared == 0:
        return {
            "level": "medium",
            "score_pct": 75,
            "label_en": "Single source available",
            "label_te": "ఒకే మూలం అందుబాటులో ఉంది",
            "sources": ["WeatherAPI.com"],
        }

    avg_t_diff = sum(temp_diffs) / len(temp_diffs) if temp_diffs else 0.0
    avg_r_diff = sum(rain_diffs) / len(rain_diffs) if rain_diffs else 0.0
    rain_match_ratio = rain_agree / compared

    # Agreement score weighted by temperature match & rain yes/no match
    t_score = max(0, 100 - avg_t_diff * 14)
    r_score = rain_match_ratio * 60 + max(0, 40 - avg_r_diff * 4)
    score = int(round(max(40, min(98, t_score * 0.45 + r_score * 0.55))))

    if score >= 82:
        level = "high"
        en = f"High agreement ({score}%): Temp ±{avg_t_diff:.1f}°C, Rain ±{avg_r_diff:.1f} mm"
        te = f"అధిక విశ్వసనీయత ({score}%): ఉష్ణోగ్రత తేడా ±{avg_t_diff:.1f}°C, వర్షం తేడా ±{avg_r_diff:.1f} మి.మీ."
    elif score >= 65:
        level = "medium"
        en = f"Moderate agreement ({score}%): Temp ±{avg_t_diff:.1f}°C, Rain ±{avg_r_diff:.1f} mm"
        te = f"మధ్యస్థ విశ్వసనీయత ({score}%): ఉష్ణోగ్రత తేడా ±{avg_t_diff:.1f}°C, వర్షం తేడా ±{avg_r_diff:.1f} మి.మీ."
    else:
        level = "low"
        en = f"Sources differ ({score}%): check updates closely"
        te = f"మూలాల మధ్య తేడా ఉంది ({score}%): తాజా అప్‌డేట్‌లను గమనించండి"

    return {
        "level": level,
        "score_pct": score,
        "avg_temp_diff": round(avg_t_diff, 1),
        "avg_rain_diff": round(avg_r_diff, 1),
        "label_en": en,
        "label_te": te,
        "sources": ["WeatherAPI.com", "Open-Meteo"],
    }


def ai_advice(place: str, crop: str, stage: str, zone: str, now: dict[str, Any],
              days: list[dict[str, Any]], confidence: dict[str, Any], language: str = "Telugu"):
    """Return {"en": ..., "local": ...} from Gemini, or None if unavailable."""
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None

    compact_days = [
        {
            "date": d["date"],
            "max_c": d["temp"],
            "min_c": d.get("temp_min"),
            "rain_pct": d["chance"],
            "rain_mm": d["rain"],
            "wind_kph": d["wind"],
            "disease_risk": (d.get("agri") or {}).get("disease_risk"),
            "water_balance_mm": (d.get("agri") or {}).get("water_balance_mm"),
            "spray_window": ((d.get("agri") or {}).get("spray_window") or {}).get("best_window_en"),
            "alerts": [a["en"] for a in d["alerts"]],
        }
        for d in days[:5]
    ]
    prompt = (
        f"You are an Andhra Pradesh agriculture officer (ANGRAU / IMD GKMS style advisor). "
        f"Location: {place} (Agro-climatic zone: {zone or 'Andhra Pradesh'}). "
        f"Crop: {crop}, Growth stage: {stage}. "
        f"Forecast source agreement: {confidence.get('score_pct', 'N/A')}%. "
        f"Weather now: {json.dumps(now, ensure_ascii=False)}. "
        f"Next 5 days data & rule alerts: {json.dumps(compact_days, ensure_ascii=False)}. "
        "Give the farmer 3 short, practical, step-by-step actions strictly grounded in this data. "
        "Include irrigation/drainage, spraying timing, and pest/disease check if relevant. "
        "Do NOT contradict the rule alerts. Do NOT recommend banned chemicals or exact pesticide doses. "
        f'Reply strictly as JSON: {{"en": "concise English text", "local": "natural farmer-friendly {language} script"}}'
    )
    try:
        reply = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": key},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            },
            timeout=20,
        )
        reply.raise_for_status()
        raw = reply.json()["candidates"][0]["content"]["parts"][0]["text"]
        out = json.loads(raw)
        if not isinstance(out, dict) or "en" not in out or "local" not in out:
            logger.warning("Gemini returned unexpected JSON shape: %s", str(out)[:200])
            return None
        return {"en": str(out["en"]), "local": str(out["local"]), "model": model}
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as exc:
        logger.warning("Gemini AI advice unavailable: %s", exc)
        return None
