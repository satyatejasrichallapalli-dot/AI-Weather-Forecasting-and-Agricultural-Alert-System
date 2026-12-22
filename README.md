# Farm  Weather Alert 🌸 (Problem Statement 7)

Telugu-first, pastel botanical **AI Weather & Agriculture Alert** web app for Andhra Pradesh farmers.

## What's Inside
- **All 28 Andhra Pradesh districts** with verified HQ coordinates, Telugu names & agro-climatic zones (works even offline!).
- **Dual free weather sources**: **WeatherAPI.com** (`forecast.json` + **`agriculture.json`** for ET₀, water balance, disease risk, leaf wetness, heat stress, and hourly spraying windows) + **Open-Meteo** cross-check & confidence score.
- **8 AP Crops × 4 Growth Stages** (`Paddy, Cotton, Chilli, Maize, Groundnut, Sugarcane, Tomato, Sunflower`) with IMD-style severity alerts and FAO-56 Kc water-balance calculations.
- **Telugu-first UX** (`తెలుగు`, `తె + En`, `English` toggle), **Telugu Voice Readout** (`speechSynthesis`), **WhatsApp Share**, **Demo Storm Mode**, and optional **Gemini AI** advice.
- **Honest 60-day 24h-ahead accuracy verification** (`verify_accuracy.py` → `accuracy_stats.json`).

## Run Locally
```bash
python -m pip install -r requirements.txt
cp .env.example .env   # then add your WEATHERAPI_KEY (and optional GEMINI_API_KEY)
python app.py
```
Open http://127.0.0.1:5000

> **Security:** Never commit `.env` (it is already in `.gitignore`). Set `WEATHERAPI_KEY` and optional `GEMINI_API_KEY` in Render Environment Variables when deploying.

## Refresh Accuracy Stats
```bash
python verify_accuracy.py
```

## Deploy to Render
New → Web Service → connect your GitHub repository:
- **Build command:** `pip install -r requirements.txt`
- **Start command:** `gunicorn app:app`
- **Environment variables:** `WEATHERAPI_KEY`, (optional) `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-3.5-flash-lite`

## Limitations & Agronomy Disclaimer
Weather forecasts and automated crop advisories support planning, not guaranteed outcomes. Always confirm chemical selections, doses, and local pest outbreaks with your **Rythu Bharosa Kendra (RBK) / ANGRAU** agriculture officer.
