const $ = id => document.getElementById(id);

let currentLang = "Telugu"; // "Telugu" | "Bilingual" | "English"
let lastData = null;
let placesData = { states: {}, ap_meta: {} };
let accuracyData = null;

const UI = {
  Telugu: {
    title: "రైతు వాతావరణ హెచ్చరిక",
    subtitle: "Farm weather alert • ఆంధ్రప్రదేశ్ స్మార్ట్ పంట సలహాలు",
    formHeading: "మీ ప్రాంతం & పంటను ఎంచుకోండి",
    state: "రాష్ట్రం",
    district: "జిల్లా",
    place: "గ్రామం లేదా పట్టణం (ఐచ్ఛికం)",
    placePh: "ఉదా: తెనాలి, అమలాపురం, నరసరావుపేట...",
    crop: "మీ పంటను ఎంచుకోండి",
    stage: "పంట దశ",
    submit: "హెచ్చరికలు పొందండి",
    demo: "నమూనా తుఫాను అలర్ట్",
    loading: "తాజా వాతావరణం & పంట సలహాలు తెస్తున్నాం…",
    nowTitle: "ప్రస్తుత వాతావరణం",
    humidity: "తేమ",
    wind: "గాలి",
    rain: "వర్షం",
    rainChance: "వర్షం అవకాశం",
    uv: "UV",
    sunrise: "సూర్యోదయం",
    sunset: "సూర్యాస్తమయం",
    waterBalance: "నీటి సమతుల్యత",
    diseaseRisk: "తెగుళ్ల ప్రమాదం",
    sprayWindow: "పిచికారీ సమయం",
    heatStress: "ఎండ ఒత్తిడి",
    leafWet: "ఆకుల తడి",
    hrs: "గం.",
    careTitle: "దశ వారీ పంట సంరక్షణ",
    aiTitle: "AI వ్యవసాయ సలహా (RBK అధికారితో నిర్ధారించుకోండి)",
    hourlyTitle: "తదుపరి గంటల వర్షం & పిచికారీ సమయాలు",
    forecastTitle: "7 రోజుల వాతావరణ & పంట హెచ్చరికలు",
    noAlert: "పెద్ద హెచ్చరికలు లేవు — పంట పనులకు అనుకూలం.",
    listen: "తెలుగులో వినండి",
    stop: "ఆపండి",
    share: "WhatsApp షేర్",
    sprayGood: "పిచికారీ OK",
    sprayMarg: "మధ్యస్థం",
    sprayPoor: "వద్దు",
    riskMap: { low: "తక్కువ", moderate: "మధ్యస్థం", high: "అధికం" },
    sevMap: { red: "అత్యవసరం", orange: "హెచ్చరిక", yellow: "జాగ్రత్త", safe: "అనుకూలం" },
    accTitle: "వాతావరణ ఖచ్చితత్వ పరిశీలన (60 రోజులు)",
    accRain: "వర్షం గుర్తింపు ఖచ్చితత్వం",
    accTemp: "±2°C లోపల ఉష్ణోగ్రత",
    accMae: "సగటు ఉష్ణోగ్రత తేడా",
    footer: "గమనిక: పురుగుమందుల మోతాదు మరియు స్థానిక తెగుళ్ల నిర్ధారణకు ఎల్లప్పుడూ మీ రైతు భరోసా కేంద్రం (RBK) / ANGRAU వ్యవసాయ అధికారిని సంప్రదించండి.",
    noSprayToday: "ఈరోజు అనుకూలం కాదు",
    errGeneric: "ఏదో లోపం జరిగింది. మళ్లీ ప్రయత్నించండి లేదా నమూనా బటన్ నొక్కండి.",
    wbDrain: "అదనపు నీరు",
    wbNeed: "నీరు అవసరం",
    wbOk: "సమతుల్యం",
    demoPill: "నమూనా డెమో డేటా",
  },
  English: {
    title: "Farm  Weather Alert",
    subtitle: "Smart Telugu & English Crop Advisories for Andhra Pradesh",
    formHeading: "Choose Your Area & Crop",
    state: "State",
    district: "District",
    place: "Village or town (optional)",
    placePh: "e.g., Tenali, Amalapuram, Narasaraopet...",
    crop: "Choose your crop",
    stage: "Crop growth stage",
    submit: "Get Crop Alerts",
    demo: "Try Demo Storm Alert",
    loading: "Fetching live weather & agronomy alerts…",
    nowTitle: "Weather Now",
    humidity: "Humidity",
    wind: "Wind",
    rain: "Rain",
    rainChance: "Rain chance",
    uv: "UV",
    sunrise: "Sunrise",
    sunset: "Sunset",
    waterBalance: "Water Balance",
    diseaseRisk: "Disease Risk",
    sprayWindow: "Best Spray Time",
    heatStress: "Heat Stress",
    leafWet: "Leaf wet",
    hrs: "hrs",
    careTitle: "Stage-Specific Crop Care",
    aiTitle: "AI Farm Advice (confirm with an RBK officer)",
    hourlyTitle: "Next Hours: Rain & Spray Windows",
    forecastTitle: "7-Day Weather & Crop Alerts",
    noAlert: "No major alerts — conditions look comfortable.",
    listen: "Listen in Telugu",
    stop: "Stop",
    share: "WhatsApp Share",
    sprayGood: "Spray OK",
    sprayMarg: "Caution",
    sprayPoor: "Skip",
    riskMap: { low: "Low", moderate: "Moderate", high: "High" },
    sevMap: { red: "Severe", orange: "Warning", yellow: "Watch", safe: "Safe" },
    accTitle: "Verified Forecast Accuracy (Last 60 Days)",
    accRain: "Rain Detection Accuracy",
    accTemp: "Temp Within ±2°C",
    accMae: "Avg Temp Error",
    footer: "Note: Always confirm pesticide choices, doses, and local outbreaks with your Rythu Bharosa Kendra (RBK) / ANGRAU agriculture officer.",
    noSprayToday: "Avoid today",
    errGeneric: "Something went wrong. Please try again or use Demo mode.",
    wbDrain: "Excess rain",
    wbNeed: "Needs water",
    wbOk: "Balanced",
    demoPill: "Demo Sample Data",
  },
};
UI.Bilingual = UI.Telugu;

function t() {
  return UI[currentLang] || UI.Telugu;
}

function add(parent, tag, text = "", className = "") {
  const el = document.createElement(tag);
  if (text !== "") el.textContent = text;
  if (className) el.className = className;
  parent.appendChild(el);
  return el;
}

function fmt(val, suffix = "") {
  if (val === null || val === undefined || Number.isNaN(Number(val))) return "—";
  return `${val}${suffix}`;
}

function formatDateLabel(iso) {
  try {
    const dt = new Date(iso + "T00:00:00");
    const locale = currentLang === "English" ? "en-IN" : "te-IN";
    const dayStr = dt.toLocaleDateString(locale, { weekday: "short", day: "numeric", month: "short" });
    return dayStr;
  } catch {
    return iso;
  }
}

function pickText(enText, teText) {
  if (currentLang === "English") return enText || teText || "";
  return teText || enText || "";
}

function applyLanguageUI() {
  const dict = t();
  document.documentElement.lang = currentLang === "English" ? "en" : "te";
  $("app-title").textContent = currentLang === "Bilingual" ? "రైతు వాతావరణ హెచ్చరిక • " : dict.title;
  $("app-subtitle").textContent = dict.subtitle;
  $("form-heading").textContent = dict.formHeading;
  $("lbl-state").textContent = dict.state;
  $("lbl-district").textContent = dict.district;
  $("lbl-place").textContent = dict.place;
  $("place").placeholder = dict.placePh;
  $("lbl-crop").textContent = dict.crop;
  $("lbl-stage").textContent = dict.stage;
  $("btn-submit-text").textContent = dict.submit;
  $("btn-demo-text").textContent = dict.demo;
  $("footer-disclaimer").textContent = dict.footer;

  document.querySelectorAll(".crop-name, .stage-name").forEach(el => {
    const en = el.dataset.en;
    const te = el.dataset.te;
    el.textContent = currentLang === "English" ? en : (currentLang === "Bilingual" ? `${te} (${en})` : te);
  });

  document.querySelectorAll(".lang-btn").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.lang === currentLang);
  });

  refreshDistrictOptions($("district").value);
  renderAccuracy();
  if (lastData) renderResult(lastData);
}

function refreshDistrictOptions(keepValue = "") {
  const state = $("state").value || "Andhra Pradesh";
  const list = placesData.states[state] || [];
  const select = $("district");
  const prev = keepValue || select.value;
  select.textContent = "";
  for (const name of list) {
    const opt = document.createElement("option");
    opt.value = name;
    const meta = state === "Andhra Pradesh" ? placesData.ap_meta[name] : null;
    const dispName = name === "Ntr" ? "NTR" : name;
    if (meta && currentLang !== "English") {
      opt.textContent = currentLang === "Bilingual" ? `${meta.te} (${dispName})` : `${meta.te} — ${meta.hq_te}`;
    } else {
      opt.textContent = meta ? `${dispName} (${meta.hq})` : dispName;
    }
    select.appendChild(opt);
  }
  if (prev && list.includes(prev)) {
    select.value = prev;
  } else if (state === "Andhra Pradesh" && list.includes("Ntr")) {
    select.value = "Ntr";
  }
}

function stopSpeech() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
}

function speakAlerts(data) {
  if (!("speechSynthesis" in window)) return;
  if (window.speechSynthesis.speaking) {
    stopSpeech();
    return;
  }
  const today = data.days[0];
  const parts = [];
  if (currentLang === "English") {
    parts.push(`${data.place}. Crop ${data.crop}. Weather now ${data.now.temperature_2m} degrees.`);
    parts.push(data.care.en);
    if (today && today.alerts.length) {
      today.alerts.slice(0, 3).forEach(a => parts.push(a.en));
    }
  } else {
    parts.push(`${data.place_te}. పంట ${data.crop_te}. ప్రస్తుతం ఉష్ణోగ్రత ${data.now.temperature_2m} డిగ్రీలు.`);
    parts.push(data.care.te);
    if (today && today.alerts.length) {
      today.alerts.slice(0, 3).forEach(a => parts.push(a.te));
    }
  }
  const utter = new SpeechSynthesisUtterance(parts.join(" "));
  utter.lang = currentLang === "English" ? "en-IN" : "te-IN";
  utter.rate = 0.94;
  const voices = window.speechSynthesis.getVoices();
  const match = voices.find(v => v.lang.toLowerCase().startsWith(currentLang === "English" ? "en" : "te"));
  if (match) utter.voice = match;
  window.speechSynthesis.speak(utter);
}

function buildWhatsAppUrl(data) {
  const today = data.days[0];
  const lines = [
    `🌸 ${data.place_te} (${data.crop_te} - ${data.stage_te})`,
    `🌡️ ప్రస్తుతం: ${fmt(data.now.temperature_2m, "°C")}, తేమ ${fmt(data.now.relative_humidity_2m, "%")}`,
    `🌿 సలహా: ${data.care.te}`,
  ];
  if (today && today.alerts.length) {
    lines.push("", `⚠️ నేటి హెచ్చరికలు (${today.date}):`);
    today.alerts.slice(0, 4).forEach(a => lines.push(`${a.icon} ${a.te}`));
  }
  lines.push("", "— Farm  Weather Alert");
  return "https://wa.me/?text=" + encodeURIComponent(lines.join("\n"));
}

function renderResult(data) {
  const dict = t();
  const root = $("result");
  root.textContent = "";
  const wrap = add(root, "div", "", "results-wrap");

  // 1. Place Banner + Confidence + Voice & WhatsApp Actions
  const banner = add(wrap, "div", "", "result-banner");
  const top = add(banner, "div", "", "banner-top");
  const placeBox = add(top, "div", "", "banner-place");
  add(placeBox, "h2", pickText(data.place, data.place_te));

  const meta = add(placeBox, "div", "", "banner-meta");
  if (data.demo) add(meta, "span", dict.demoPill, "pill demo");
  if (data.zone_en || data.zone_te) {
    add(meta, "span", `📍 ${pickText(data.zone_en, data.zone_te)}`, "pill zone");
  }
  const conf = data.confidence || {};
  const confPill = add(
    meta, "span",
    `🛡️ ${pickText(conf.label_en, conf.label_te)}`,
    `pill conf-${conf.level || "medium"}`
  );
  confPill.title = (conf.sources || []).join(" + ");

  const actions = add(top, "div", "", "banner-actions");
  if ("speechSynthesis" in window) {
    const readBtn = add(actions, "button", `🔊 ${dict.listen}`, "btn-mini");
    readBtn.type = "button";
    readBtn.addEventListener("click", () => speakAlerts(data));
  }
  const waLink = add(actions, "a", `📲 ${dict.share}`, "btn-mini wa");
  waLink.href = buildWhatsAppUrl(data);
  waLink.target = "_blank";
  waLink.rel = "noopener noreferrer";
  waLink.style.textDecoration = "none";

  if (data.note_te) {
    add(banner, "p", data.note_te, "fallback-note");
  }

  // Official WeatherAPI government alerts if any
  for (const oa of (data.official_alerts || [])) {
    const box = add(wrap, "div", "", "official-banner");
    add(box, "strong", `🚨 ${oa.event || "Weather Alert"} (${oa.severity || ""})`);
    add(box, "span", oa.headline || oa.desc);
  }

  // 2. Current Weather Hero Card
  const nowCard = add(wrap, "article", "", "card now-card");
  const tempWrap = add(nowCard, "div", "", "now-temp-wrap");
  add(tempWrap, "div", fmt(data.now.temperature_2m, "°C"), "now-temp");
  const skyText = currentLang === "English" ? (data.now.sky || "") : (data.now.sky_te || data.now.sky || "");
  add(tempWrap, "div", skyText, "now-sky");

  const nowDetails = add(nowCard, "div", "", "now-details");
  const cleanTime = data.now.time ? String(data.now.time).replace("T", " ") : "";
  add(nowDetails, "h3", `${dict.nowTitle}${cleanTime ? ` (${cleanTime})` : ""}`);
  const nm = add(nowDetails, "div", "", "now-metrics");
  add(nm, "span", `💧 ${dict.humidity}: ${fmt(data.now.relative_humidity_2m, "%")}`);
  add(nm, "span", `🌬️ ${dict.wind}: ${fmt(data.now.wind_speed_10m, " km/h")}`);
  add(nm, "span", `🌧️ ${dict.rain}: ${fmt(data.now.precipitation, " mm")}`);
  if (data.now.uv !== null && data.now.uv !== undefined) {
    add(nm, "span", `🌞 ${dict.uv}: ${data.now.uv}`);
  }
  if (data.astro && (data.astro.sunrise || data.astro.sunset)) {
    const ar = add(nowDetails, "div", "", "astro-row");
    if (data.astro.sunrise) add(ar, "span", `🌅 ${dict.sunrise}: ${data.astro.sunrise}`);
    if (data.astro.sunset) add(ar, "span", `🌇 ${dict.sunset}: ${data.astro.sunset}`);
  }

  // 3. Today's Agri-Science Metrics Strip
  const today = data.days[0];
  if (today && today.agri) {
    const ag = today.agri;
    const grid = add(wrap, "div", "", "agri-grid");

    const wb = ag.water_balance_mm;
    let wbText = "—";
    let wbSub = "";
    if (wb !== null && wb !== undefined) {
      const n = Number(wb);
      wbText = `${n > 0 ? "+" : ""}${n.toFixed(1)} mm`;
      wbSub = n > 5 ? dict.wbDrain : (n < -2 ? dict.wbNeed : dict.wbOk);
    }
    const t1 = add(grid, "div", "", "agri-tile tone-mint");
    add(t1, "span", `💧 ${dict.waterBalance}`, "agri-label");
    add(t1, "span", wbText, "agri-value");
    if (wbSub) add(t1, "span", wbSub, "agri-sub");

    const rKey = String(ag.disease_risk || "low").toLowerCase();
    const t2 = add(grid, "div", "", "agri-tile tone-pink");
    add(t2, "span", `🍄 ${dict.diseaseRisk}`, "agri-label");
    add(t2, "span", dict.riskMap[rKey] || rKey, "agri-value");
    add(t2, "span", `${dict.leafWet}: ${fmt(ag.leaf_wet_hours, ` ${dict.hrs}`)}`, "agri-sub");

    const sw = ag.spray_window || {};
    const swVal = currentLang === "English" ? (sw.best_window_en || dict.noSprayToday) : (sw.best_window_te || dict.noSprayToday);
    const t3 = add(grid, "div", "", "agri-tile tone-lilac");
    add(t3, "span", `🧴 ${dict.sprayWindow}`, "agri-label");
    add(t3, "span", swVal, "agri-value");
    if (sw.top_reason && !sw.best_window_en) {
      add(t3, "span", currentLang === "English" ? sw.top_reason : (sw.top_reason_te || sw.top_reason), "agri-sub");
    }

    const t4 = add(grid, "div", "", "agri-tile tone-peach");
    add(t4, "span", `☀️ ${dict.heatStress}`, "agri-label");
    add(t4, "span", fmt(ag.heat_stress_hours ?? 0, ` ${dict.hrs}`), "agri-value");
    if (ag.et0_mm !== null && ag.et0_mm !== undefined) {
      add(t4, "span", `ET₀: ${ag.et0_mm} mm`, "agri-sub");
    }
  }

  // 4. Stage-Specific Crop Care Card
  const careCard = add(wrap, "article", "", "card care-card");
  add(careCard, "h3", `${data.crop_icon || "🌿"} ${dict.careTitle} — ${pickText(data.crop, data.crop_te)} (${pickText(data.stage_en, data.stage_te)})`);
  add(careCard, "p", pickText(data.care.en, data.care.te));
  if (currentLang === "Bilingual") add(careCard, "p", data.care.en, "sec-lang");

  // Optional Gemini AI Advice Card
  if (data.ai) {
    const aiCard = add(wrap, "article", "", "card ai-card");
    add(aiCard, "h3", `✨ ${dict.aiTitle}`);
    add(aiCard, "p", currentLang === "English" ? data.ai.en : data.ai.local);
    if (currentLang === "Bilingual") add(aiCard, "p", data.ai.en, "sec-lang");
  }

  // 5. Hourly Rain & Spray Timeline
  if (data.hourly_24h && data.hourly_24h.length) {
    add(wrap, "h3", `🕒 ${dict.hourlyTitle}`, "section-title");
    const strip = add(wrap, "div", "", "hourly-strip");
    for (const h of data.hourly_24h.slice(0, 16)) {
      const sStatus = (h.spray || "").toLowerCase();
      const chip = add(strip, "div", "", `hour-chip ${sStatus === "good" ? "spray-good" : (sStatus === "poor" ? "spray-poor" : "")}`);
      add(chip, "div", h.label || "", "hour-time");
      add(chip, "div", fmt(h.temp, "°"), "hour-temp");
      add(chip, "div", `💧 ${fmt(h.rain_chance, "%")}`, "hour-rain");
      if (sStatus) {
        const lbl = sStatus === "good" ? dict.sprayGood : (sStatus === "poor" ? dict.sprayPoor : dict.sprayMarg);
        add(chip, "span", lbl, `hour-tag ${sStatus}`);
      }
    }
  }

  // 6. 7-Day Forecast Cards
  add(wrap, "h3", `📅 ${dict.forecastTitle}`, "section-title");
  const list = add(wrap, "div", "", "days-list");
  for (const day of data.days) {
    const sev = day.severity || "safe";
    const card = add(list, "article", "", `day-card sev-${sev}`);

    const head = add(card, "div", "", "day-head");
    const left = add(head, "div");
    add(left, "div", formatDateLabel(day.date), "day-date");
    const dSky = currentLang === "English" ? (day.sky || "") : (day.sky_te || day.sky || "");
    if (dSky) add(left, "div", dSky, "day-sky");
    add(head, "span", dict.sevMap[sev] || sev, `sev-badge ${sev}`);

    const metrics = add(card, "div", "", "day-metrics");
    const tRange = day.temp_min !== null && day.temp_min !== undefined
      ? `${day.temp_min}°–${day.temp}°C`
      : fmt(day.temp, "°C");
    add(metrics, "span", `🌡️ ${tRange}`);
    add(metrics, "span", `🌧️ ${dict.rainChance}: ${fmt(day.chance, "%")} (${fmt(day.rain, " mm")})`);
    add(metrics, "span", `💨 ${dict.wind}: ${fmt(day.wind, " km/h")}`);
    if (day.humidity !== null && day.humidity !== undefined) {
      add(metrics, "span", `💧 ${dict.humidity}: ${day.humidity}%`);
    }

    const alertsBox = add(card, "div", "", "alert-list");
    if (!day.alerts.length) {
      const item = add(alertsBox, "div", "", "alert-item safe");
      add(item, "span", "✅", "alert-icon");
      add(item, "p", dict.noAlert);
    } else {
      for (const alert of day.alerts) {
        const item = add(alertsBox, "div", "", `alert-item ${alert.severity || "info"}`);
        add(item, "span", alert.icon || "⚠️", "alert-icon");
        const body = add(item, "div");
        add(body, "p", pickText(alert.en, alert.te));
        if (currentLang === "Bilingual") add(body, "p", alert.en, "alt-sub");
      }
    }
  }
}

function renderAccuracy() {
  const card = $("accuracy-card");
  if (!accuracyData || accuracyData.available === false || !accuracyData.rain_detection_pct) {
    card.hidden = true;
    return;
  }
  const dict = t();
  card.hidden = false;
  $("acc-title").textContent = dict.accTitle;
  $("acc-badge-pill").textContent = `📊 ${accuracyData.districts_tested} AP Districts`;
  const stats = $("acc-stats");
  stats.textContent = "";
  const makeStat = (num, lbl) => {
    const s = add(stats, "div", "", "acc-stat");
    add(s, "div", num, "acc-num");
    add(s, "div", lbl, "acc-lbl");
  };
  makeStat(`${accuracyData.rain_detection_pct}%`, dict.accRain);
  makeStat(`${accuracyData.temp_within_2c_pct}%`, dict.accTemp);
  makeStat(`±${accuracyData.temp_mae_c}°C`, dict.accMae);
  $("acc-note").textContent = currentLang === "English" ? accuracyData.note_en : accuracyData.note_te;
}

async function fetchAlerts(demo = false) {
  stopSpeech();
  const dict = t();
  const submitBtn = $("btn-submit");
  const demoBtn = $("btn-demo");
  const result = $("result");
  submitBtn.disabled = true;
  demoBtn.disabled = true;
  result.textContent = "";
  add(result, "div", dict.loading, "status-box");

  const query = new URLSearchParams({
    state: $("state").value || "Andhra Pradesh",
    district: $("district").value || "",
    place: $("place").value.trim(),
    crop: document.querySelector("input[name=crop]:checked").value,
    stage: document.querySelector("input[name=stage]:checked").value,
    lang: currentLang,
    demo: demo ? "1" : "0",
  });

  try {
    const reply = await fetch("/api/alerts?" + query);
    const rawText = await reply.text();
    let data = null;
    try {
      data = JSON.parse(rawText);
    } catch {
      throw new Error(dict.errGeneric);
    }
    if (!reply.ok) throw new Error(data.error || dict.errGeneric);
    lastData = data;
    renderResult(data);
    $("result").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (err) {
    result.textContent = "";
    add(result, "div", err.message || dict.errGeneric, "status-box error");
  } finally {
    submitBtn.disabled = false;
    demoBtn.disabled = false;
  }
}

// Event listeners
$("alert-form").addEventListener("submit", e => {
  e.preventDefault();
  fetchAlerts(false);
});
$("btn-demo").addEventListener("click", () => fetchAlerts(true));

document.querySelectorAll(".lang-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    currentLang = btn.dataset.lang;
    applyLanguageUI();
  });
});

$("state").addEventListener("change", () => refreshDistrictOptions());

// Load states & verified AP districts
fetch("/api/places")
  .then(r => r.json())
  .then(payload => {
    placesData = payload;
    const select = $("state");
    select.textContent = "";
    const names = Object.keys(payload.states || {}).sort();
    for (const s of names) add(select, "option", s);
    if (payload.states["Andhra Pradesh"]) select.value = "Andhra Pradesh";
    refreshDistrictOptions("Ntr");
  })
  .catch(() => {
    $("state").options[0].textContent = "Andhra Pradesh";
  });

// Load 30-day measured accuracy card
fetch("/api/accuracy")
  .then(r => r.json())
  .then(data => {
    accuracyData = data;
    renderAccuracy();
  })
  .catch(() => {});

applyLanguageUI();
