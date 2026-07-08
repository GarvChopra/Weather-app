# AreaPulse — Disaster Intelligence Engine

AI-powered disaster intelligence that converts weather forecasts into
role-specific operational recommendations for Government and NGO portals.

## What this is

Not a weather app. Weather is the *input*.
Operational recommendations are the *output*.

```
Weather APIs  →  Intelligence Engine  →  /api/weather/briefing?role=
                                                       │
                               ┌───────────────────────┤
                               ▼                       ▼
                     Government portal           NGO portal
                     (drop in 4 widgets)         (drop in 4 widgets)
```

## Folder structure

```
areapulse-disaster-intelligence/
│
├── core/                   ← EXISTING CODE (move your files here)
│   ├── engine.py           ← MOVE your existing engine.py here
│   ├── fire_stations.py    ← MOVE your existing fire_stations.py here
│   └── training/           ← MOVE train_model.py, create_labels.py here
│
├── intelligence/           ← NEW — Impact + Recommendation engines
│   ├── impact_engine.py    ← Computes infrastructure/community impact
│   ├── recommendation_engine.py  ← Role-specific actions + priorities
│   └── preparedness.py    ← NGO preparedness scoring
│
├── api/                    ← Flask API layer
│   ├── app.py              ← Flask application factory
│   └── routes/
│       ├── predict.py      ← Existing prediction routes (as Blueprint)
│       ├── briefing.py     ← NEW /api/weather/briefing?role=
│       └── health.py       ← Health check
│
├── widgets/                ← NEW — 6 embeddable widgets
│   ├── ai_briefing/        ← Drop into any portal
│   ├── impact/
│   ├── action/
│   ├── alert/
│   ├── preparedness/
│   └── hazard_map/
│
├── data/
│   ├── static/             ← NEW static datasets
│   │   ├── critical_infrastructure.json
│   │   └── shelters.json
│   ├── training/           ← MOVE your CSV training data here
│   └── models/             ← ML pkl files (auto-created on train)
│
├── config/
│   └── settings.py         ← All environment variables + app config
│
└── run.py                  ← Entry point
```

## Setup

```bash
# 1. Copy existing files
cp path/to/engine.py          core/engine.py
cp path/to/fire_stations.py   core/fire_stations.py
cp path/to/train_model.py     core/training/train_model.py
cp path/to/create_labels.py   core/training/create_labels.py
cp -r path/to/models/         data/models/
cp -r path/to/data/           data/training/

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set environment variables
cp .env.example .env
# Edit .env with your API keys

# 4. Run
python run.py
```

## Widget integration

Drop any widget into existing Gov/NGO portal:

```html
<!-- In your Government portal HTML -->
<div data-ap-widget="briefing" data-role="gov" id="ap-briefing-gov"></div>
<div data-ap-widget="impact"   data-role="gov" id="ap-impact-gov"></div>
<div data-ap-widget="action"   data-role="gov" id="ap-action-gov"></div>
<div data-ap-widget="alert"    data-role="gov" id="ap-alert-gov"></div>

<!-- Load the widget bundle -->
<link  rel="stylesheet" href="/widgets/styles/base.css">
<script src="/widgets/widget_loader.js"></script>
```

```html
<!-- In your NGO portal HTML -->
<div data-ap-widget="briefing"      data-role="ngo" id="ap-briefing-ngo"></div>
<div data-ap-widget="impact"        data-role="ngo" id="ap-impact-ngo"></div>
<div data-ap-widget="preparedness"  data-role="ngo" id="ap-prep-ngo"></div>
<div data-ap-widget="alert"         data-role="ngo" id="ap-alert-ngo"></div>

<link  rel="stylesheet" href="/widgets/styles/base.css">
<script src="/widgets/widget_loader.js"></script>
```

## The one API call

```
GET /api/weather/briefing?role=gov&lat=28.65&lng=77.23

{
  "role": "gov",
  "briefing": {
    "priority_area": "Chandni Chowk",
    "alert_level": "Warning",
    "confidence": 93,
    "preparation_hours": 4.5,
    "actions": ["Deploy DJB drainage teams", "Inspect substations"],
    "impact": {
      "roads_affected": 12,
      "hospitals_at_risk": 2,
      "departments_needed": ["DJB", "BSES"]
    }
  }
}

GET /api/weather/briefing?role=ngo&lat=28.65&lng=77.23

{
  "role": "ngo",
  "briefing": {
    "priority_area": "Chandni Chowk",
    "alert_level": "Warning",
    "confidence": 93,
    "preparation_hours": 4.5,
    "actions": ["Open Shelter A", "Pre-position food supplies"],
    "impact": {
      "families_at_risk": 8200,
      "volunteers_needed": 24,
      "shelters_needed": 3,
      "resources": { "food_kits": 820, "water_liters": 40000 }
    }
  }
}
```

## Build phases

- Phase 1 (Weeks 1–2): Backend — intelligence/ + api/routes/briefing.py
- Phase 2 (Weeks 3–5): Core widgets — ai_briefing, impact, action, alert
- Phase 3 (Weeks 6–8): Role-specific — preparedness, hazard_map
- Phase 4 (Weeks 9–12): Drop widgets into existing portals
