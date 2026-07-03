"""
train_model.py — FIRE RISK EXTENSION
=====================================
Changes from base version:
  [FIRE] FEATURES extended with fire-specific columns
  [FIRE] LABELS extended with label_fire (6th output)
  [FIRE] Fire-specific feature importance block printed after training
  [FIRE] Second sanity check: dry heatwave + broken wire vs monsoon
  [FIRE] model_meta.json version bumped to 4.0

Architecture unchanged: single MultiOutputClassifier(XGBoost, n_jobs=-1)
Backward compatible: if label_fire column missing in training data,
it is skipped and a warning is printed.
"""

import pandas as pd
import numpy as np
import joblib
import json
import os
from datetime import datetime
from sklearn.multioutput import MultiOutputClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

# ── FEATURE LIST ──────────────────────────────────────────────
FEATURES = [
    # Area fixed
    'drain', 'elev', 'road_age', 'infra_age', 'wp', 'pop',
    # Temporal
    'month', 'hour',
    # Live weather (core)
    'rain_1h', 'rain_3h', 'rain_6h', 'rain_24h',
    'temp', 'wind', 'gust', 'humid',
    'pressure', 'press_trend', 'visibility',
    'weathercode', 'storm_now', 'thunder_now',
    # Open issues context
    'open_water', 'open_sewage', 'open_pothole',
    'open_garbage', 'open_elec',
    # Real-time complaint velocity
    'complaint_vel',
    # [FIRE] Weather fire features
    'apparent_temp',       # feels-like temperature
    'solar_rad',           # solar radiation (W/m²)
    'soil_moisture',       # soil moisture 0-7cm (proxy for dryness)
    # [FIRE] Fire environment features
    'consec_dry_days',     # rolling dry day streak
    'drought_index',       # 0-1 normalised drought
    'fuel_load',           # dynamic fuel = static vegetation × dryness
    'forest_prox',         # proximity to forest/ridge (0-1)
    'agri_prox',           # proximity to agricultural land (0-1)
    'power_dist',          # overhead power line density (0-1)
    'petrol_risk',         # petrol pump/LPG/fuel store proximity (0-1)
    'heat_flag',           # 1 if temp >= 40°C
    'fire_weather',        # 1 if temp>=38 + humid<35 + gust>20
]

LABELS = [
    'label_flood',
    'label_pothole_worsen',
    'label_sewage_overflow',
    'label_garbage_flood',
    'label_elec_hazard',
    'label_fire',           # [FIRE]
]

# Fire features for the importance printout
FIRE_FEATURES = [
    'apparent_temp', 'solar_rad', 'soil_moisture',
    'consec_dry_days', 'drought_index', 'fuel_load',
    'forest_prox', 'agri_prox', 'power_dist', 'petrol_risk',
    'heat_flag', 'fire_weather', 'temp', 'gust', 'humid', 'thunder_now',
]


def load_data():
    path = 'data/labelled_training_data.csv'
    if not os.path.exists(path):
        print("ERROR: Run create_labels.py first")
        return None
    df = pd.read_csv(path)
    print(f"Loaded {len(df):,} rows")

    # [FIRE] Backward compat: fill missing fire columns with 0
    fire_cols = ['apparent_temp','solar_rad','soil_moisture',
                 'consec_dry_days','drought_index','fuel_load',
                 'forest_prox','agri_prox','power_dist','petrol_risk',
                 'heat_flag','fire_weather','label_fire']
    missing = [c for c in fire_cols if c not in df.columns]
    if missing:
        print(f"[FIRE] WARNING: {len(missing)} fire columns missing — filling with 0.")
        print(f"       Run download_training_data.py + create_labels.py again for full fire training.")
        for c in missing:
            df[c] = 0

    return df


def encode_area(df):
    le = LabelEncoder()
    df['area_enc'] = le.fit_transform(df['area'])
    return df, le


def train(df):
    df, le = encode_area(df)

    feats = ['area_enc'] + FEATURES
    avail = [f for f in feats if f in df.columns]

    # Only train on labels that exist and have variance
    avail_labels = []
    for lbl in LABELS:
        if lbl not in df.columns:
            print(f"[WARN] Label {lbl} not in data — skipping")
            continue
        pos_rate = df[lbl].fillna(0).mean()
        if pos_rate == 0 or pos_rate == 1:
            print(f"[WARN] Label {lbl} has no variance (pos_rate={pos_rate:.3f}) — skipping")
            continue
        avail_labels.append(lbl)

    print(f"Training on {len(avail_labels)} labels: {avail_labels}")

    X = df[avail].fillna(0)
    Y = df[avail_labels].fillna(0).astype(int)

    X_train, X_test, Y_train, Y_test = train_test_split(
        X, Y, test_size=0.2, random_state=42
    )

    print(f"Training: {len(X_train):,} rows | Test: {len(X_test):,} rows")
    print(f"Features: {len(avail)} | Labels: {len(avail_labels)}")

    base_clf = XGBClassifier(
        n_estimators     = 300,
        max_depth        = 6,
        learning_rate    = 0.05,
        subsample        = 0.8,
        colsample_bytree = 0.8,
        eval_metric      = 'logloss',
        random_state     = 42,
        n_jobs           = -1,
        verbosity        = 0,
    )

    model = MultiOutputClassifier(base_clf, n_jobs=-1)
    print("\nTraining MultiOutput XGBoost...")
    model.fit(X_train, Y_train)
    print("Training complete")

    # ── Evaluate ──────────────────────────────────────────────
    print(f"\n{'='*55}")
    print("EVALUATION (test set)")
    Y_prob = np.array(model.predict_proba(X_test))

    evaluation = {
        'trained_at':  datetime.now().isoformat(),
        'n_train':     len(X_train),
        'n_test':      len(X_test),
        'n_features':  len(avail),
        'labels':      {},
    }

    for i, label in enumerate(avail_labels):
        try:
            probs    = Y_prob[i][:, 1]
            auc      = roc_auc_score(Y_test.iloc[:, i], probs)
            pos_rate = float(Y_test.iloc[:, i].mean())
            evaluation['labels'][label] = {
                'auc':      round(float(auc), 3),
                'pos_rate': round(pos_rate * 100, 1),
            }
            flag = ' ← [FIRE]' if label == 'label_fire' else ''
            print(f"  {label:<30} AUC={auc:.3f}  pos_rate={pos_rate*100:.1f}%{flag}")
        except Exception as e:
            evaluation['labels'][label] = {'error': str(e)}
            print(f"  {label:<30} could not evaluate: {e}")

    # ── Overall feature importance ─────────────────────────────
    importances = np.mean(
        [est.feature_importances_ for est in model.estimators_], axis=0
    )
    feat_imp = sorted(zip(avail, importances), key=lambda x: x[1], reverse=True)
    evaluation['top_features'] = [
        {'feature': f, 'importance': round(float(imp), 4)}
        for f, imp in feat_imp[:10]
    ]
    print(f"\nTop 10 features (all labels):")
    for feat, imp in feat_imp[:10]:
        bar = '█' * int(imp * 80)
        print(f"  {feat:<28} {bar} {imp:.3f}")

    # [FIRE] Fire-specific feature importance
    fire_label_idx = avail_labels.index('label_fire') if 'label_fire' in avail_labels else None
    if fire_label_idx is not None:
        fire_imps = model.estimators_[fire_label_idx].feature_importances_
        fire_feat_imp = sorted(zip(avail, fire_imps), key=lambda x: x[1], reverse=True)
        print(f"\nTop 10 features for label_fire:")
        for feat, imp in fire_feat_imp[:10]:
            bar = '█' * int(imp * 80)
            tag = ' ←' if feat in FIRE_FEATURES else ''
            print(f"  {feat:<28} {bar} {imp:.3f}{tag}")
        evaluation['fire_top_features'] = [
            {'feature': f, 'importance': round(float(imp), 4)}
            for f, imp in fire_feat_imp[:10]
        ]

    return model, le, avail, avail_labels, X_test, Y_test, evaluation


def save_model(model, le, features, labels, evaluation=None):
    os.makedirs('models', exist_ok=True)
    joblib.dump(model, 'models/storm_model.pkl')
    joblib.dump(le,    'models/area_encoder.pkl')

    meta = {
        'features':   features,
        'labels':     labels,
        'version':    '4.0',                        # [FIRE] bumped
        'type':       'MultiOutputXGBoost',
        'trained_on': 'Open-Meteo Delhi 2019-2024 + AreaPulse issues + fire risk labels',
        'trained_at': datetime.now().isoformat(),
    }
    json.dump(meta, open('models/model_meta.json', 'w'), indent=2)
    if evaluation:
        json.dump(evaluation, open('models/model_evaluation.json', 'w'), indent=2)
    print(f"\nSaved models/storm_model.pkl ({len(features)} features, {len(labels)} labels)")
    print(f"Saved models/area_encoder.pkl")
    print(f"Saved models/model_meta.json  (version 4.0)")


def main():
    df = load_data()
    if df is None:
        return

    model, le, features, labels, X_test, Y_test, evaluation = train(df)
    save_model(model, le, features, labels, evaluation)

    # ── Sanity check 1: Monsoon — fire risk should be LOW ─────
    print(f"\n{'='*55}")
    print("SANITY CHECK 1 — Chandni Chowk, thunderstorm + heavy rain")
    try:
        ae = int(le.transform(['Chandni Chowk'])[0])
    except Exception:
        ae = 0

    monsoon_row = {f: 0 for f in features}
    monsoon_row.update({
        'area_enc': ae, 'drain': 0.0, 'elev': 0.0, 'road_age': 1.0,
        'infra_age': 1.0, 'wp': 0.0, 'pop': 1.0, 'month': 7, 'hour': 14,
        'rain_1h': 18.0, 'rain_3h': 45.0, 'rain_6h': 65.0, 'rain_24h': 80.0,
        'temp': 32.0, 'wind': 45.0, 'gust': 70.0, 'humid': 92.0,
        'pressure': 998.0, 'press_trend': -4.5, 'visibility': 400.0,
        'weathercode': 95, 'storm_now': 1, 'thunder_now': 1,
        'open_water': 2, 'open_sewage': 3, 'open_pothole': 4,
        'open_garbage': 2, 'open_elec': 1, 'complaint_vel': 4,
        # [FIRE] wet monsoon conditions — fire should be near 0
        'apparent_temp': 34.0, 'solar_rad': 100.0, 'soil_moisture': 0.45,
        'consec_dry_days': 0, 'drought_index': 0.0, 'fuel_load': 0.1,
        'forest_prox': 0.1, 'agri_prox': 0.0, 'power_dist': 0.9,
        'petrol_risk': 0.8, 'heat_flag': 0, 'fire_weather': 0,
    })
    sample = pd.DataFrame([monsoon_row])[features]
    probs  = np.array(model.predict_proba(sample))
    print("Predicted risks:")
    for i, label in enumerate(labels):
        prob = probs[i][0][1] * 100
        flag = ' ← should be LOW' if label == 'label_fire' else ''
        print(f"  {label:<30} {prob:5.1f}%{flag}")

    # ── Sanity check 2: Dry heatwave + broken wire ─────────────
    print(f"\nSANITY CHECK 2 — Vasant Vihar, dry heatwave + broken wire")
    try:
        ae2 = int(le.transform(['Vasant Vihar'])[0])
    except Exception:
        ae2 = 0

    fire_row = {f: 0 for f in features}
    fire_row.update({
        'area_enc': ae2, 'drain': 1.0, 'elev': 1.0, 'road_age': 0.0,
        'infra_age': 0.0, 'wp': 0.5, 'pop': 0.25, 'month': 5, 'hour': 15,
        'rain_1h': 0.0, 'rain_3h': 0.0, 'rain_6h': 0.0, 'rain_24h': 0.0,
        'temp': 44.0, 'wind': 30.0, 'gust': 55.0, 'humid': 18.0,
        'pressure': 1002.0, 'press_trend': 0.5, 'visibility': 5000.0,
        'weathercode': 3, 'storm_now': 0, 'thunder_now': 0,
        'open_water': 0, 'open_sewage': 0, 'open_pothole': 1,
        'open_garbage': 1, 'open_elec': 3, 'complaint_vel': 2,
        # [FIRE] dry heatwave conditions — fire should be HIGH
        'apparent_temp': 48.0, 'solar_rad': 850.0, 'soil_moisture': 0.05,
        'consec_dry_days': 12, 'drought_index': 0.4, 'fuel_load': 0.65,
        'forest_prox': 0.8, 'agri_prox': 0.1, 'power_dist': 0.3,
        'petrol_risk': 0.2, 'heat_flag': 1, 'fire_weather': 1,
    })
    sample2 = pd.DataFrame([fire_row])[features]
    probs2  = np.array(model.predict_proba(sample2))
    print("Predicted risks:")
    for i, label in enumerate(labels):
        prob = probs2[i][0][1] * 100
        flag = ' ← should be HIGH' if label == 'label_fire' else ''
        bar  = '█' * int(prob / 5)
        print(f"  {label:<30} {prob:5.1f}% {bar}{flag}")


if __name__ == '__main__':
    main()