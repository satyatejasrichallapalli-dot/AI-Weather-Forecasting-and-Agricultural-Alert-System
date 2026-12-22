"""Honest 60-day advance-forecast verification across 8 Andhra Pradesh districts.

Uses Open-Meteo's Previous Runs API to compare genuine 24-hour-ahead forecasts
(`previous_day1`) against the subsequent realized weather (`temperature_2m` and
`precipitation`), aggregated to daily max temperature and daily total rainfall.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

from ap_districts import ACCURACY_BENCHMARK_DISTRICTS, AP_DISTRICTS


def _fetch(url: str) -> dict:
    req = Request(url, headers={"User-Agent": "farm-weather-alert/2.0"})
    with urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _aggregate_daily(hourly: dict, temp_key: str, rain_key: str):
    t_by_day: dict[str, list[float]] = defaultdict(list)
    r_by_day: dict[str, list[float]] = defaultdict(list)
    for ts, temp, rain in zip(hourly["time"], hourly[temp_key], hourly[rain_key]):
        day = str(ts)[:10]
        if temp is not None:
            t_by_day[day].append(float(temp))
        if rain is not None:
            r_by_day[day].append(float(rain))
    out = {}
    for day in sorted(set(t_by_day) | set(r_by_day)):
        if len(t_by_day[day]) >= 20 and len(r_by_day[day]) >= 20:
            out[day] = (max(t_by_day[day]), sum(r_by_day[day]))
    return out


def run_benchmark(days: int = 60) -> dict:
    end = date.today() - timedelta(days=2)
    start = end - timedelta(days=days - 1)

    total_days = 0
    rain_hits = 0
    wet_days_actual = 0
    wet_days_caught = 0
    temp_hits_2c = 0
    temp_errors = []
    district_results = []

    for name in ACCURACY_BENCHMARK_DISTRICTS:
        info = AP_DISTRICTS[name]
        lat, lon = info["lat"], info["lon"]
        url = (
            f"https://previous-runs-api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}&start_date={start}&end_date={end}"
            f"&hourly=temperature_2m,temperature_2m_previous_day1,"
            f"precipitation,precipitation_previous_day1&timezone=Asia/Kolkata"
        )
        try:
            hourly = _fetch(url)["hourly"]
        except Exception as exc:
            print(f"Skipping {name}: {exc}", file=sys.stderr)
            continue

        actual = _aggregate_daily(hourly, "temperature_2m", "precipitation")
        fc_d1 = _aggregate_daily(hourly, "temperature_2m_previous_day1", "precipitation_previous_day1")

        d_total = d_rain_hit = d_temp_hit = 0
        d_errs = []
        for day, (obs_t, obs_r) in actual.items():
            if day not in fc_d1:
                continue
            fc_t, fc_r = fc_d1[day]
            d_total += 1
            err = abs(fc_t - obs_t)
            d_errs.append(err)
            if err <= 2.0:
                d_temp_hit += 1
            obs_wet = obs_r >= 2.5
            fc_wet = fc_r >= 2.5
            if obs_wet == fc_wet:
                d_rain_hit += 1
            if obs_wet:
                wet_days_actual += 1
                if fc_wet:
                    wet_days_caught += 1

        if d_total:
            total_days += d_total
            rain_hits += d_rain_hit
            temp_hits_2c += d_temp_hit
            temp_errors.extend(d_errs)
            district_results.append({
                "district": name,
                "te": info["te"],
                "days": d_total,
                "rain_hit_pct": round(d_rain_hit * 100 / d_total, 1),
                "temp_within_2c_pct": round(d_temp_hit * 100 / d_total, 1),
                "temp_mae_c": round(sum(d_errs) / len(d_errs), 2),
            })

    if not total_days:
        raise RuntimeError("Could not collect verification samples.")

    summary = {
        "method": "24h-ahead forecast (previous_day1) vs realized weather",
        "period_start": str(start),
        "period_end": str(end),
        "districts_tested": len(district_results),
        "total_district_days": total_days,
        "rain_detection_pct": round(rain_hits * 100 / total_days, 1),
        "rainy_days_actual": wet_days_actual,
        "rainy_days_caught": wet_days_caught,
        "rainy_recall_pct": round(wet_days_caught * 100 / wet_days_actual, 1) if wet_days_actual else None,
        "temp_within_2c_pct": round(temp_hits_2c * 100 / total_days, 1),
        "temp_mae_c": round(sum(temp_errors) / len(temp_errors), 2),
        "note_en": (
            f"Honest 60-day backtest ({start} to {end}) comparing real 24-hour-ahead "
            "Open-Meteo forecasts against subsequent weather across 8 AP districts "
            f"({total_days} district-days, rain threshold ≥ 2.5 mm/day). Live WeatherAPI + "
            "Open-Meteo agreement is also calculated on every request."
        ),
        "note_te": (
            f"గత 60 రోజులలో ({start} నుండి {end} వరకు) 8 ఆంధ్రప్రదేశ్ జిల్లాల అసలైన 24 గంటల ముందు అంచనాలను "
            f"తర్వాతి వాస్తవ వాతావరణంతో పోల్చి లెక్కించాం ({total_days} జిల్లా-రోజులు, వర్షం ≥ 2.5 మి.మీ./రోజు). "
            "ప్రతి అలర్ట్ వద్ద WeatherAPI + Open-Meteo పోలిక విశ్వసనీయత కూడా కనిపిస్తుంది."
        ),
        "districts": district_results,
    }
    out_path = Path(__file__).parent / "accuracy_stats.json"
    out_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(run_benchmark(60), ensure_ascii=False, indent=2))
