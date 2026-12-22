"""IMD/ANGRAU-aligned agronomy rules, crop growth stages, and natural Telugu advice.

Note: Always confirm chemical treatments and local outbreaks with your Rythu Bharosa
Kendra (RBK) / ANGRAU agriculture officer.
"""
from __future__ import annotations

STAGES = {
    "sowing": {"en": "Sowing / Nursery", "te": "విత్తే / నారుమడి దశ", "emoji": "🌱"},
    "vegetative": {"en": "Vegetative Growth", "te": "పెరుగుదల దశ", "emoji": "🌿"},
    "flowering": {"en": "Flowering / Fruiting", "te": "పూత / గింజ దశ", "emoji": "🌸"},
    "harvest": {"en": "Harvest / Drying", "te": "కోత / ఆరబెట్టే దశ", "emoji": "🧺"},
}

CROPS = {
    "Paddy": {
        "te": "వరి",
        "icon": "🌾",
        "kc": {"sowing": 1.05, "vegetative": 1.15, "flowering": 1.25, "harvest": 0.90},
        "heat_limit": 37,
        "rain": (
            "Drain excess standing water from bunds and postpone top-dressing urea/fertiliser.",
            "గట్ల నుండి ఎక్కువ నీటిని బయటకు పంపండి. యూరియా/ఎరువులు వేయడం వాయిదా వేయండి.",
        ),
        "heat": (
            "Maintain 3–5 cm standing water to cool the root zone and prevent spikelet sterility.",
            "వేర్లు చల్లగా ఉండేందుకు పొలంలో 3–5 సెం.మీ. నీరు నిల్వ ఉంచండి (పూత రాలకుండా).",
        ),
        "disease": (
            "High leaf wetness raises blast & sheath blight risk. Inspect lower leaves and avoid excess nitrogen.",
            "ఆకులపై తేమ ఎక్కువగా ఉన్నందున అగ్గి తెగులు, పొడ తెగులు వచ్చే అవకాశం ఉంది. క్రింది ఆకులను గమనించండి, ఎక్కువ యూరియా వేయవద్దు.",
        ),
        "stages": {
            "sowing": (
                "Keep nursery beds moist (not submerged) and protect young seedlings from heavy splashes.",
                "నారుమడిని తేమగా ఉంచండి (మునిగిపోకుండా). భారీ వర్షం పడితే నీరు తీసేయండి.",
            ),
            "vegetative": (
                "Check water level daily and watch closely for stem borer dead-hearts or leaf folder.",
                "నీటి మట్టాన్ని రోజూ గమనించండి. కాండం తొలిచే పురుగు, ఆకు చుట్టు పురుగును పరిశీలించండి.",
            ),
            "flowering": (
                "Avoid moisture stress during panicle & grain filling. Check for BPH (brown planthopper) at stem base.",
                "పూత, పాలు పోసుకునే దశలో నీటి లోటు రానివ్వకండి. పిలకల మొదలులో దోమపోటును (BPH) గమనించండి.",
            ),
            "harvest": (
                "Keep harvested paddy sheaves covered with tarpaulin and avoid drying on damp ground.",
                "కోసిన వరి ఓదెలను టార్పాలిన్‌తో కప్పి ఉంచండి. తడి నేలపై ధాన్యం ఆరబెట్టవద్దు.",
            ),
        },
    },
    "Cotton": {
        "te": "పత్తి",
        "icon": "☁️",
        "kc": {"sowing": 0.40, "vegetative": 0.80, "flowering": 1.15, "harvest": 0.65},
        "heat_limit": 39,
        "rain": (
            "Open drainage furrows immediately to prevent waterlogging and boll rot; pick open bolls before rain.",
            "నీరు నిల్వకుండా మురుగు కాలువలు తీయండి (కాయ కుళ్లు రాకుండా). విప్పిన పత్తిని వర్షానికి ముందే ఏరుకోండి.",
        ),
        "heat": (
            "Give light irrigation in the evening to prevent square and flower drop.",
            "మొగ్గలు, పూత రాలకుండా ఉండేందుకు సాయంత్రం వేళ తేలికపాటి నీరు పెట్టండి.",
        ),
        "disease": (
            "Warm humid nights favour sucking pests, Alternaria leaf spot, and boll rot. Inspect undersides of leaves.",
            "వేడి, తేమ వాతావరణం వల్ల రసం పీల్చే పురుగులు, ఆకు మచ్చ తెగులు, కాయ కుళ్లు రావచ్చు. ఆకుల క్రింది భాగాన్ని పరిశీలించండి.",
        ),
        "stages": {
            "sowing": (
                "Ensure gentle moisture for germination and fill gaps after heavy rain.",
                "విత్తనాలు మొలకెత్తడానికి సరిపడా తేమ ఉంచండి. వర్షం తర్వాత ఖాళీలలో మళ్లీ విత్తండి.",
            ),
            "vegetative": (
                "Keep rows weed-free and scout for aphids, jassids, and whitefly.",
                "సాలు మధ్య కలుపు తీయండి. పేనుబంక, పచ్చదోమ, తెల్లదోమను గమనించండి.",
            ),
            "flowering": (
                "Use pheromone traps to monitor pink bollworm in developing bolls.",
                "కాయలలో గులాబీ రంగు పురుగును గుర్తించేందుకు లింగాకర్షక బుట్టలు వాడండి.",
            ),
            "harvest": (
                "Pick dry, clean cotton in morning hours after dew dries; store in dry gunny bags.",
                "మంచు ఆరిన తర్వాత ఉదయం పొడి పత్తిని ఏరండి, పొడి సంచులలో నిల్వ చేయండి.",
            ),
        },
    },
    "Chilli": {
        "te": "మిర్చి",
        "icon": "🌶️",
        "kc": {"sowing": 0.60, "vegetative": 0.90, "flowering": 1.15, "harvest": 0.85},
        "heat_limit": 36,
        "rain": (
            "Drain stagnant water quickly to avoid root wilt & Phytophthora blight; cover drying chillies.",
            "వేరు కుళ్లు, ఎండు తెగులు రాకుండా పొలంలో నీటిని వెంటనే తీసేయండి. ఆరబెట్టిన మిర్చిని టార్పాలిన్‌తో కప్పండి.",
        ),
        "heat": (
            "Give light evening irrigation and maintain mulch to prevent flower drop and blossom-end stress.",
            "పూత రాలకుండా సాయంత్రం తేలికపాటి నీరు పెట్టండి, తేమ నిలిచేందుకు మల్చింగ్ వాడండి.",
        ),
        "disease": (
            "Humid dew-heavy hours boost powdery mildew, Anthracnose fruit rot (die-back), and leaf curl risk.",
            "అధిక తేమ, మంచు వల్ల బూడిద తెగులు, కాయ కుళ్లు, ఆకు ముడత వచ్చే అవకాశం ఎక్కువ. పంటను గమనించండి.",
        ),
        "stages": {
            "sowing": (
                "Protect chilli nursery beds with raised ridges and shade netting against hot sun or heavy rain.",
                "నారుమడిని ఎత్తైన బెడ్లపై పెంచండి. ఎండ లేదా భారీ వర్షం నుండి నీడ వలలతో రక్షించండి.",
            ),
            "vegetative": (
                "Scout tender shoots for thrips, mites, and upward/downward leaf curling.",
                "లేత ఆకులపై తామర పురుగులు, నల్లి మరియు ఆకు ముడతను గమనించండి.",
            ),
            "flowering": (
                "Avoid spraying during peak heat; check flower buds for fruit borer and thrips.",
                "ఎండ ఎక్కువగా ఉన్నప్పుడు పిచికారీ చేయవద్దు. పూతలో కాయతొలిచే పురుగు, తామర పురుగులను చూడండి.",
            ),
            "harvest": (
                "Harvest bright red chillies on sunny days and spread thinly on clean tarpaulins.",
                "ఎండ రోజుల్లో పండిన మిర్చిని కోసి శుభ్రమైన టార్పాలిన్‌పై పలుచగా ఆరబెట్టండి.",
            ),
        },
    },
    "Maize": {
        "te": "మొక్కజొన్న",
        "icon": "🌽",
        "kc": {"sowing": 0.40, "vegetative": 0.85, "flowering": 1.20, "harvest": 0.60},
        "heat_limit": 38,
        "rain": (
            "Maize is sensitive to waterlogging — open drainage channels within hours of heavy rain.",
            "మొక్కజొన్న నీరు నిలవడాన్ని తట్టుకోలేదు — భారీ వర్షం తర్వాత వెంటనే మురుగు కాలువలు తెరవండి.",
        ),
        "heat": (
            "Irrigate promptly, especially at tasseling/silking, to avoid barren cobs.",
            "ముఖ్యంగా పూత, కంకి దశలో నీరు పెట్టండి — లేకుంటే గింజలు సరిగా కట్టవు.",
        ),
        "disease": (
            "Persistent humidity increases turcicum leaf blight and sheath blight risk; monitor lower leaves.",
            "అధిక తేమ వల్ల ఆకు ఎండు తెగులు రావచ్చు. క్రింది ఆకులపై మచ్చలను పరిశీలించండి.",
        ),
        "stages": {
            "sowing": (
                "Sow on ridges/furrows for easy drainage and keep soil evenly moist for uniform emergence.",
                "నీరు పోయే సౌకర్యం ఉండేలా బోదెలపై విత్తండి, మొలక కోసం తేమ నిలపండి.",
            ),
            "vegetative": (
                "Open leaf whorls and look for fall armyworm (FAW) frass or window-pane damage.",
                "మొవ్వలను తెరిచి కత్తెర పురుగు (FAW) నష్టాన్ని పరిశీలించండి.",
            ),
            "flowering": (
                "Never allow dry stress during tasseling and silking — water demand is highest now.",
                "పూత, పీచు వచ్చే సమయంలో నీటి ఎద్దడి రానివ్వకండి — ఈ దశలో నీటి అవసరం ఎక్కువ.",
            ),
            "harvest": (
                "Pick mature cobs once husks dry; dry grains well before bagging to stop mould.",
                "పొట్టు ఎండిన తర్వాత కంకులు కోసి, బూజు పట్టకుండా గింజలను బాగా ఆరబెట్టండి.",
            ),
        },
    },
    "Groundnut": {
        "te": "వేరుశనగ",
        "icon": "🥜",
        "kc": {"sowing": 0.40, "vegetative": 0.75, "flowering": 1.15, "harvest": 0.60},
        "heat_limit": 38,
        "rain": (
            "Drain water quickly and keep lifted/harvested pods covered to prevent sprouting and aflatoxin mould.",
            "నీరు వెంటనే బయటకు పంపండి. తీసిన కాయలు మొలకెత్తకుండా, బూజు పట్టకుండా టార్పాలిన్‌తో కప్పండి.",
        ),
        "heat": (
            "Give light evening irrigation to support peg penetration and pod filling.",
            "ఊడలు భూమిలోకి దిగడానికి, కాయ ఊరడానికి సాయంత్రం తేలికపాటి నీరు పెట్టండి.",
        ),
        "disease": (
            "High leaf wetness triggers tikka leaf spot and rust. Check lower canopy leaves regularly.",
            "ఆకులపై తడి ఎక్కువగా ఉన్నందున టిక్కా ఆకు మచ్చ, తుప్పు తెగులు రావచ్చు. క్రింది ఆకులను గమనించండి.",
        ),
        "stages": {
            "sowing": (
                "Maintain light moist topsoil; avoid deep crusting after sudden rain showers.",
                "నేల పైపొర తేమగా ఉంచండి. వర్షం తర్వాత పెంకు కట్టకుండా చూడండి.",
            ),
            "vegetative": (
                "Check leaves for leaf miner, red hairy caterpillar, and early yellow spots.",
                "ఆకు తొలిచే పురుగు, గొంగళి పురుగు, పసుపు మచ్చలను పరిశీలించండి.",
            ),
            "flowering": (
                "Keep soil soft and moist for pegging; avoid disturbing pegs during inter-cultivation.",
                "ఊడలు దిగే సమయంలో నేలను మెత్తగా, తేమగా ఉంచండి. అంతరకృషిలో ఊడలకు హాని కలగకుండా చూడండి.",
            ),
            "harvest": (
                "Lift pods in dry weather and dry to safe moisture before storing indoors.",
                "పొడి వాతావరణంలో కాయలు తీసి, పూర్తిగా ఆరిన తర్వాతే ఇంట్లో నిల్వ చేయండి.",
            ),
        },
    },
    "Sugarcane": {
        "te": "చెరకు",
        "icon": "🎋",
        "kc": {"sowing": 0.45, "vegetative": 1.05, "flowering": 1.25, "harvest": 0.75},
        "heat_limit": 40,
        "rain": (
            "Clear drainage channels thoroughly to prevent root rot and lodging in soft wet soil.",
            "వేరు కుళ్లు రాకుండా, తడి నేలలో చెరకు పడిపోకుండా మురుగు కాలువలు శుభ్రం చేయండి.",
        ),
        "heat": (
            "Irrigate regularly and mulch inter-rows with dry trash/leaves to save soil moisture.",
            "క్రమంగా నీరు పెట్టండి, తేమ నిలిచేందుకు సాలు మధ్య ఎండు ఆకులతో మల్చింగ్ వేయండి.",
        ),
        "disease": (
            "Warm humid conditions raise red rot and smut risk. Remove affected clumps promptly.",
            "తేమ, వేడి వాతావరణంలో ఎర్రకుళ్లు, కాటుక తెగులు రావచ్చు. సోకిన గెడలను వెంటనే తీసేయండి.",
        ),
        "stages": {
            "sowing": (
                "Keep furrows lightly moist for uniform bud sprouting and prevent sett rot.",
                "కనుపులు బాగా మొలకెత్తడానికి బోదెలను తేలికపాటి తేమతో ఉంచండి.",
            ),
            "vegetative": (
                "Watch for early shoot borer and perform timely earthing-up to strengthen stalks.",
                "మొవ్వ పురుగును గమనించి, గెడలు బలంగా ఉండేందుకు మట్టి ఎగదోయండి.",
            ),
            "flowering": (
                "Propping/tying tall canes together reduces wind lodging damage.",
                "బలమైన గాలులకు చెరకు పడిపోకుండా జతలుగా కట్టి ఊతం ఇవ్వండి.",
            ),
            "harvest": (
                "Stop irrigation 2–3 weeks before cutting to improve sugar recovery.",
                "చక్కెర శాతం పెరగడానికి కోతకు 2–3 వారాల ముందు నీరు పెట్టడం ఆపండి.",
            ),
        },
    },
    "Tomato": {
        "te": "టమాటా",
        "icon": "🍅",
        "kc": {"sowing": 0.60, "vegetative": 0.85, "flowering": 1.15, "harvest": 0.80},
        "heat_limit": 35,
        "rain": (
            "Drain beds quickly and stake plants upright so fruits don't touch wet soil and rot.",
            "నీరు నిల్వకుండా బెడ్ల నుండి తీసేయండి. కాయలు తడి నేలకు తగిలి కుళ్ళిపోకుండా కర్రలతో కట్టండి.",
        ),
        "heat": (
            "Use gentle irrigation and partial shade if afternoon sun crosses 35°C to reduce flower drop.",
            "మధ్యాహ్నం ఎండ 35°C దాటితే పూత రాలకుండా తేలికపాటి నీరు, నీడ వల వాడండి.",
        ),
        "disease": (
            "Smith-period / high leaf wetness strongly favours early & late blight. Inspect foliage daily.",
            "ఆకులపై తేమ ఎక్కువగా ఉండటంతో అగ్గి/ఆకు మాడు తెగులు (బ్లైట్) ప్రమాదం ఉంది. రోజూ ఆకులను గమనించండి.",
        ),
        "stages": {
            "sowing": (
                "Use raised nursery trays/beds protected from heavy rain and whiteflies.",
                "భారీ వర్షం, తెల్లదోమ నుండి రక్షించేలా ఎత్తైన నారుమడి/ట్రేలలో పెంచండి.",
            ),
            "vegetative": (
                "Tie plants to stakes early and remove lower yellowing leaves for airflow.",
                "మొక్కలను ముందుగానే కర్రలకు కట్టండి, గాలి ఆడేలా క్రింది పసుపు ఆకులను తీసేయండి.",
            ),
            "flowering": (
                "Keep soil moisture steady (avoid dry-wet swings) to prevent blossom-end rot & fruit cracking.",
                "కాయలు పగలకుండా తేమను సమానంగా ఉంచండి (బాగా ఎండి మళ్లీ తడవకుండా).",
            ),
            "harvest": (
                "Pick mature fruits in the cool morning and keep crates out of direct sun.",
                "ఉదయం చల్లని వేళ కాయలను కోసి, నీడలో ఉంచండి.",
            ),
        },
    },
    "Sunflower": {
        "te": "పొద్దుతిరుగుడు",
        "icon": "🌻",
        "kc": {"sowing": 0.35, "vegetative": 0.75, "flowering": 1.15, "harvest": 0.45},
        "heat_limit": 38,
        "rain": (
            "Prevent standing water around stems and protect maturing heads from head rot.",
            "మొక్క మొదలులో నీరు నిల్వకుండా చూడండి, పూత తలలు కుళ్ళిపోకుండా కాపాడండి.",
        ),
        "heat": (
            "Irrigate during bud and seed-filling stages for plump, oil-rich seeds.",
            "మొగ్గ, గింజ కట్టే దశలలో నీరు పెడితే గింజలు బాగా నిండి నూనె శాతం పెరుగుతుంది.",
        ),
        "disease": (
            "Cool humid mornings raise Alternaria blight & downy mildew risk. Check leaf undersides.",
            "చల్లని, తేమ ఉదయాల్లో ఆకు మచ్చ, బూజు తెగులు రావచ్చు. ఆకుల క్రింది భాగాన్ని చూడండి.",
        ),
        "stages": {
            "sowing": (
                "Ensure clean furrow drainage and thin extra seedlings for good head size.",
                "మంచి తల సైజు కోసం ఎక్కువ మొక్కలను పలుచగా చేసి, నీరు పోయే దారి చేయండి.",
            ),
            "vegetative": (
                "Keep field weed-free and scout for tobacco caterpillar or capitulum borer.",
                "కలుపు లేకుండా ఉంచి, లద్దె పురుగును గమనించండి.",
            ),
            "flowering": (
                "Avoid daytime chemical sprays — honeybees pollinate sunflower and boost yield!",
                "పగలు మందులు పిచికారీ చేయవద్దు — తేనెటీగల పరాగసంపర్కం వల్ల దిగుబడి పెరుగుతుంది!",
            ),
            "harvest": (
                "Harvest when the back of heads turns lemon-yellow; dry seeds well before storing.",
                "తల వెనుక భాగం పసుపు రంగులోకి మారినప్పుడు కోసి, గింజలను బాగా ఆరబెట్టండి.",
            ),
        },
    },
}


def enrich_agri(crop: str, stage: str, temp_max, rain_mm, hum_mean, agri: dict | None):
    """Fill missing ETc / water balance values using FAO-56 Kc for non-native WeatherAPI crops."""
    ag = dict(agri or {})
    kc = CROPS[crop]["kc"].get(stage, 1.0)
    et0 = ag.get("et0_mm")
    rain = float(rain_mm or 0)

    if et0 is not None and (not ag.get("is_crop_native") or ag.get("etc_mm") is None):
        etc = round(float(et0) * kc, 2)
        ag["etc_mm"] = etc
        ag["water_balance_mm"] = round(rain - etc, 2)
        ag["kc_used"] = kc
    elif ag.get("etc_mm") is not None:
        ag["kc_used"] = ag.get("kc_used") or kc

    # Fallback disease risk estimation when agriculture.json wasn't returned
    if not ag.get("disease_risk"):
        hum = float(hum_mean or 0)
        tmax = float(temp_max or 0)
        if (hum >= 85 and 20 <= tmax <= 33) or (rain >= 15 and hum >= 78):
            ag["disease_risk"] = "high"
        elif hum >= 75 and 18 <= tmax <= 34:
            ag["disease_risk"] = "moderate"
        else:
            ag["disease_risk"] = "low"
    return ag


def alerts_for(crop: str, stage: str, temp, chance, rain, wind,
               has_thunder: bool = False, humidity=None, agri: dict | None = None):
    """Return prioritized, IMD/ANGRAU-aligned alerts with severity, Telugu & English text."""
    found = []
    crop_info = CROPS[crop]
    temp_v = float(temp or 0)
    chance_v = float(chance or 0)
    rain_v = float(rain or 0)
    wind_v = float(wind or 0)
    hum_v = float(humidity or 0)
    ag = agri or {}

    # 1. Thunderstorm / lightning safety (critical life-safety alert!)
    if has_thunder:
        found.append({
            "severity": "red",
            "category": "storm",
            "icon": "⛈️",
            "en": "Thunderstorm & lightning alert. Stay away from open fields, tall trees, and electric poles. Postpone spraying.",
            "te": "ఉరుములు, మెరుపుల హెచ్చరిక. బహిరంగ పొలాల్లో, చెట్ల క్రింద లేదా కరెంటు స్తంభాల దగ్గర ఉండకండి. పిచికారీ వాయిదా వేయండి.",
        })

    # 2. IMD-style Rainfall tiers
    rain_en, rain_te = crop_info["rain"]
    if rain_v >= 64.5:
        found.append({
            "severity": "red",
            "category": "rain",
            "icon": "🌊",
            "en": f"Heavy to very heavy rain ({rain_v:.0f} mm). Protect harvest & clear drains immediately. Do not spray. {rain_en}",
            "te": f"భారీ నుండి అతి భారీ వర్షం ({rain_v:.0f} మి.మీ.). పంటను రక్షించుకోండి, వెంటనే నీరు పోయే దారి చేయండి. పిచికారీ చేయవద్దు. {rain_te}",
        })
    elif rain_v >= 20 or chance_v >= 70:
        found.append({
            "severity": "orange",
            "category": "rain",
            "icon": "🌧️",
            "en": f"Rain alert ({chance_v:.0f}% chance, ~{rain_v:.1f} mm). Do not spray pesticide. {rain_en}",
            "te": f"వర్షం హెచ్చరిక ({chance_v:.0f}% అవకాశం, ~{rain_v:.1f} మి.మీ.). పురుగుమందు పిచికారీ చేయవద్దు. {rain_te}",
        })
    elif rain_v >= 5 or chance_v >= 45:
        found.append({
            "severity": "yellow",
            "category": "rain",
            "icon": "🌦️",
            "en": f"Light rain possible ({chance_v:.0f}% chance). Avoid spraying right before showers; keep harvested produce covered.",
            "te": f"తేలికపాటి వర్షం అవకాశం ({chance_v:.0f}%). వర్షానికి ముందు మందు పిచికారీ చేయవద్దు; కోసిన పంటను కప్పి ఉంచండి.",
        })

    # 3. Heatwave / Crop Heat Stress
    heat_en, heat_te = crop_info["heat"]
    heat_hrs = float(ag.get("heat_stress_hours") or 0)
    if temp_v >= 41:
        found.append({
            "severity": "red",
            "category": "heat",
            "icon": "🔥",
            "en": f"Severe heatwave ({temp_v:.1f}°C). Avoid outdoor work 12–4 PM. {heat_en}",
            "te": f"తీవ్రమైన వడగాల్పు ({temp_v:.1f}°C). మధ్యాహ్నం 12–4 గంటల మధ్య పొలంలో పని చేయకండి. {heat_te}",
        })
    elif temp_v >= crop_info["heat_limit"] or heat_hrs >= 3:
        hrs_note_en = f" ({heat_hrs:.0f} heat-stress hrs)" if heat_hrs >= 1 else ""
        hrs_note_te = f" ({heat_hrs:.0f} గంటల ఎండ ఒత్తిడి)" if heat_hrs >= 1 else ""
        found.append({
            "severity": "orange",
            "category": "heat",
            "icon": "☀️",
            "en": f"Heat stress alert ({temp_v:.1f}°C{hrs_note_en}). {heat_en}",
            "te": f"ఎండ ఒత్తిడి హెచ్చరిక ({temp_v:.1f}°C{hrs_note_te}). {heat_te}",
        })

    # 4. Wind / Spray drift / Lodging
    if wind_v >= 50:
        found.append({
            "severity": "red",
            "category": "wind",
            "icon": "🌀",
            "en": f"Very strong wind ({wind_v:.0f} km/h). Support tall crops, secure shade nets/tarpaulins, and do not spray.",
            "te": f"అతి బలమైన గాలులు ({wind_v:.0f} కి.మీ./గం.). ఎత్తైన పంటలకు ఊతం ఇవ్వండి, టార్పాలిన్లు గట్టిగా కట్టండి. పిచికారీ చేయవద్దు.",
        })
    elif wind_v >= 35:
        found.append({
            "severity": "orange",
            "category": "wind",
            "icon": "💨",
            "en": f"Strong wind ({wind_v:.0f} km/h). Do not spray — chemical drift risk is high.",
            "te": f"బలమైన గాలులు ({wind_v:.0f} కి.మీ./గం.). పురుగుమందు పిచికారీ చేయవద్దు — గాలికి మందు కొట్టుకుపోతుంది.",
        })

    # 5. Disease & Fungal Risk (from WeatherAPI leaf_wet_hours / smith_period / disease_risk!)
    d_risk = str(ag.get("disease_risk") or "").lower()
    leaf_wet = float(ag.get("leaf_wet_hours") or 0)
    smith = int(ag.get("smith_period") or 0)
    dis_en, dis_te = crop_info["disease"]
    if d_risk == "high" or smith == 1 or leaf_wet >= 10:
        found.append({
            "severity": "orange",
            "category": "disease",
            "icon": "🍄",
            "en": f"High fungal/pest risk (leaf wet {leaf_wet:.0f}h). {dis_en}",
            "te": f"అధిక తెగుళ్ల ప్రమాదం (ఆకుల తడి {leaf_wet:.0f} గం.). {dis_te}",
        })
    elif d_risk == "moderate" and (leaf_wet >= 5 or hum_v >= 72):
        found.append({
            "severity": "yellow",
            "category": "disease",
            "icon": "🔍",
            "en": f"Moderate disease watch (leaf wet {leaf_wet:.0f}h). Check leaves in morning for early spots.",
            "te": f"మధ్యస్థ తెగుళ్ల హెచ్చరిక (ఆకుల తడి {leaf_wet:.0f} గం.). ఉదయం వేళ ఆకులపై మచ్చలు ఉన్నాయేమో చూడండి.",
        })

    # 6. Quantitative Water Balance / Irrigation (WeatherAPI ETc - Rain!)
    wb = ag.get("water_balance_mm")
    if wb is not None and rain_v < 10:
        wb_v = float(wb)
        if wb_v <= -5.0:
            need = abs(wb_v)
            found.append({
                "severity": "info",
                "category": "irrigation",
                "icon": "💧",
                "en": f"High crop water demand (~{need:.1f} mm deficit today). Plan evening or morning irrigation.",
                "te": f"పంటకు నీటి అవసరం ఎక్కువ (~{need:.1f} మి.మీ. లోటు). ఉదయం లేదా సాయంత్రం నీరు పెట్టడం మంచిది.",
            })
        elif wb_v <= -2.0:
            need = abs(wb_v)
            found.append({
                "severity": "info",
                "category": "irrigation",
                "icon": "💦",
                "en": f"Light water deficit (~{need:.1f} mm). Check soil moisture before irrigating.",
                "te": f"తేలికపాటి నీటి లోటు (~{need:.1f} మి.మీ.). నేలలో తేమ చూసి అవసరమైతే నీరు పెట్టండి.",
            })

    # 7. Spraying Window Tip (if no rain/storm/high-wind alert)
    spray_w = ag.get("spray_window") or {}
    has_block = any(a["category"] in ("storm", "rain", "wind") and a["severity"] in ("red", "orange") for a in found)
    if not has_block and spray_w.get("best_window_en"):
        found.append({
            "severity": "safe",
            "category": "spray",
            "icon": "🧴",
            "en": f"Best spray window: {spray_w['best_window_en']} (calm wind & good humidity).",
            "te": f"పిచికారీకి ఉత్తమ సమయం: {spray_w['best_window_te']} (తక్కువ గాలి, అనుకూల తేమ).",
        })
    elif not has_block and spray_w.get("top_reason"):
        found.append({
            "severity": "info",
            "category": "spray",
            "icon": "⏳",
            "en": f"Spraying conditions marginal ({spray_w['top_reason']}). Check wind & dew before spraying.",
            "te": f"పిచికారీకి వాతావరణం పాక్షికంగానే అనుకూలం ({spray_w['top_reason_te']}). గాలి, మంచు చూసి మాత్రమే పిచికారీ చేయండి.",
        })

    # Order highest severity first
    order = {"red": 0, "orange": 1, "yellow": 2, "info": 3, "safe": 4}
    found.sort(key=lambda a: order.get(a["severity"], 5))
    return found


def day_severity(alerts: list[dict]) -> str:
    if not alerts:
        return "safe"
    for sev in ("red", "orange", "yellow"):
        if any(a["severity"] == sev for a in alerts):
            return sev
    return "safe"


def stage_care(crop: str, stage: str) -> dict[str, str]:
    en, te = CROPS[crop]["stages"].get(stage, CROPS[crop]["stages"]["vegetative"])
    return {"en": en, "te": te}
