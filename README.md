# Farm  Weather Alert 🌸 (Problem Statement 7)

Telugu-first, pastel botanical **AI Weather & Agriculture Alert** web app for Andhra Pradesh farmers.

## What's Inside
- **All 28 Andhra Pradesh districts** with verified HQ coordinates, Telugu names & agro-climatic zones (works even offline!).
- **Dual free weather sources**: **WeatherAPI.com** (`forecast.json` + **`agriculture.json`** for ET₀, water balance, disease risk, leaf wetness, heat stress, and hourly spraying windows) + **Open-Meteo** cross-check & confidence score.
- **8 AP Crops × 4 Growth Stages** (`Paddy, Cotton, Chilli, Maize, Groundnut, Sugarcane, Tomato, Sunflower`) with IMD-style severity alerts and FAO-56 Kc water-balance calculations.
- **Telugu-first UX** (`తెలుగు`, `తె + En`, `English` toggle), **Telugu Voice Readout** (`speechSynthesis`), **WhatsApp Share**, **Demo Storm Mode**, and optional **Gemini AI** advice.
- **Honest 60-day 24h-ahead accuracy verification** (`verify_accuracy.py` → `accuracy_stats.json`).

## Run Locally
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000

Add your real `WEATHERAPI_KEY` to `.env`; `GEMINI_API_KEY` is optional. The example file contains placeholders only. Never commit `.env` or real API keys.

## Refresh Accuracy Stats
```bash
python verify_accuracy.py
```

## Deploy to Render
The repository includes a Render Blueprint in `render.yaml`.

1. Push the repository to GitHub.
2. In Render, choose **New → Blueprint** and connect the repository.
3. Enter your `WEATHERAPI_KEY` when prompted. `GEMINI_API_KEY` is optional.
4. Deploy; Render builds with `pip install -r requirements.txt` and starts the app with Gunicorn.

The Blueprint uses Render's free web-service plan, which may spin down after inactivity and take a little time to wake up. Keep API keys in Render's environment-variable settings, not in GitHub.

## Limitations & Agronomy Disclaimer
Weather forecasts and automated crop advisories support planning, not guaranteed outcomes. Always confirm chemical selections, doses, and local pest outbreaks with your **Rythu Bharosa Kendra (RBK) / ANGRAU** agriculture officer.
