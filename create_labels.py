"""
create_labels.py — FIRE RISK EXTENSION
=======================================
Changes from base version:
  [FIRE] Adds label_fire as 6th output label
  [FIRE] Labels grounded in real citizen reports (fire, garbage_burning,
         electricity sparks, petrol/fuel keywords)
  [FIRE] Weather-driven heuristic backstop for hours with no matching report
  [FIRE] Five label scenarios that model learns:
         1. Heatwave + broken wire / transformer blast
         2. Heatwave + garbage/open burning
         3. High temp + low humidity + wind
         4. Dry streak + high fuel load + lightning
         5. Petrol/fuel + electrical spark

All existing label logic unchanged.
"""

import pandas as pd
import os
from datetime import datetime, timedelta

DATABASE_URL = os.environ.get('DATABASE_URL', '')

# [FIRE] Keywords that indicate fire ignition sources in descriptions
_SPARK_KW  = {'spark','short circuit','short-circuit','naked wire','exposed wire',
               'broken wire','dangling wire','wire down','wire snap','transformer burst',
               'transformer blast','capacitor blast','arc flash','explod','blast'}
_FIRE_KW   = {'fire','smoke','burning','blaze','flame','ablaze','ignit'}
_BURN_KW   = {'garbage burn','waste burn','open burn','straw burn','crop burn',
               'bonfire','cigarette','bidi','campfire','diwali cracker','cracker'}
_FUEL_KW   = {'petrol','diesel','lpg','gas cylinder','cylinder','fuel',
               'kerosene','paint','thinner','solvent','chemical'}


def load_issues_from_postgres():
    try:
        import psycopg2, psycopg2.extras
        conn = psycopg2.connect(DATABASE_URL, connect_timeout=10)
        cur  = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("""
            SELECT id, area, tag, severity, status,
                   timestamp, lat, lng, upvotes,
                   escalated, resolved_at, description
            FROM issues
            ORDER BY timestamp ASC
        """)
        rows = [dict(r) for r in cur.fetchall()]
        cur.close(); conn.close()
        print(f"Loaded {len(rows)} issues from Postgres")
        return rows
    except Exception as e:
        print(f"Postgres connection failed: {e}")
        print("Using sample data for labelling demonstration")
        return _sample_issues()


def _sample_issues():
    import random
    from datetime import datetime, timedelta
    random.seed(42)
    rows = []
    areas = ['Chandni Chowk','Paharganj','Kashmere Gate','Dwarka','Rohini',
             'Okhla','Hauz Khas','Vasant Vihar','Mehrauli']
    tags  = ['pothole','water','sewage','garbage','electricity','fire','garbage']
    for i in range(200):
        filed = datetime(2023, 4, 1) + timedelta(days=random.randint(0,180),
                                                   hours=random.randint(0,23))
        tag = random.choice(tags)
        # Add plausible descriptions for fire-related issues
        if tag == 'electricity' and random.random() < 0.3:
            desc = random.choice([
                'Naked wire hanging from pole, sparks visible',
                'Short circuit in market, broken wire on road',
                'Transformer burst near school',
                'Exposed wire near petrol pump',
                'Wire snap on main road',
            ])
        elif tag == 'fire':
            desc = random.choice([
                'Small fire near garbage dump',
                'Smoke coming from burning waste',
                'Open burning near forest edge',
            ])
        elif tag == 'garbage' and random.random() < 0.2:
            desc = 'Garbage burning near residential area, strong smoke'
        else:
            desc = f'Civic issue in {random.choice(areas)}'
        rows.append({
            'id':          i+1,
            'area':        random.choice(areas),
            'tag':         tag,
            'severity':    random.choice(['high','medium','low']),
            'status':      random.choice(['open','resolved']),
            'timestamp':   filed.timestamp(),
            'upvotes':     random.randint(0, 15),
            'description': desc,
        })
    return rows


def _desc_has(desc, keywords):
    """Return True if any keyword appears in desc."""
    d = desc.lower()
    return any(kw in d for kw in keywords)


def create_labels(df_weather, issues):
    import numpy as np

    df_issues = pd.DataFrame(issues)
    df_issues['filed_dt'] = pd.to_datetime(df_issues['timestamp'], unit='s')
    # Ensure description column exists
    if 'description' not in df_issues.columns:
        df_issues['description'] = ''
    df_issues['description'] = df_issues['description'].fillna('')

    print(f"Creating labels from {len(df_issues)} real issues...")
    print(f"Labelling {len(df_weather):,} weather rows...")

    # Pre-group issues by area and tag
    issue_groups   = {}   # (area, tag) → list of filed_dt
    issue_by_area  = {}   # area → list of issue dicts (for keyword scanning)
    for area in df_issues['area'].unique():
        area_df = df_issues[df_issues['area'] == area]
        issue_by_area[area] = area_df.to_dict('records')
        for tag in ['water','sewage','pothole','garbage','electricity',
                    'tree','noise','fire']:
            key = (area, tag)
            issue_groups[key] = area_df[area_df['tag'] == tag]['filed_dt'].tolist()

    # Existing label lists
    open_water_list       = []
    open_sewage_list      = []
    open_pothole_list     = []
    open_garbage_list     = []
    open_elec_list        = []
    complaint_vel_list    = []
    label_flood           = []
    label_pothole_worsen  = []
    label_sewage_overflow = []
    label_garbage_flood   = []
    label_elec_hazard     = []

    # [FIRE] New label list
    label_fire            = []

    for idx, row in df_weather.iterrows():
        area = row['area']
        try:
            dt = datetime.fromisoformat(row['datetime'])
        except Exception:
            for lst in [open_water_list, open_sewage_list, open_pothole_list,
                        open_garbage_list, open_elec_list, complaint_vel_list,
                        label_flood, label_pothole_worsen, label_sewage_overflow,
                        label_garbage_flood, label_elec_hazard, label_fire]:
                lst.append(0)
            continue

        window_start = dt
        window_end   = dt + timedelta(hours=6)
        lookback     = dt - timedelta(days=7)

        def count_open(tag):
            times = issue_groups.get((area, tag), [])
            return sum(1 for t in times if lookback <= t <= window_start)

        def count_new(tag):
            times = issue_groups.get((area, tag), [])
            return sum(1 for t in times if window_start < t <= window_end)

        w_open = count_open('water')
        s_open = count_open('sewage')
        p_open = count_open('pothole')
        g_open = count_open('garbage')
        e_open = count_open('electricity')

        vel_start = dt - timedelta(hours=2)
        vel = sum(
            sum(1 for t in issue_groups.get((area, tag), [])
                if vel_start <= t <= dt)
            for tag in ['water','sewage','pothole','garbage']
        )

        new_water   = count_new('water')
        new_sewage  = count_new('sewage')
        new_pothole = count_new('pothole')
        new_garbage = count_new('garbage')
        new_elec    = count_new('electricity')

        open_water_list.append(w_open)
        open_sewage_list.append(s_open)
        open_pothole_list.append(p_open)
        open_garbage_list.append(g_open)
        open_elec_list.append(e_open)
        complaint_vel_list.append(vel)

        rain  = row.get('rain_3h', 0)
        drain = row.get('drain',   0.5)
        temp  = float(row.get('temp',  25))
        gust  = float(row.get('gust',   0))
        code  = int(row.get('weathercode', 0))
        humid = float(row.get('humid', 60))

        label_flood.append(int(
            new_water >= 1 or new_sewage >= 1 or
            (rain > 10 and drain < 0.3 and (w_open + s_open) > 0)
        ))
        label_pothole_worsen.append(int(
            new_pothole >= 1 or
            (rain > 5 and p_open > 0 and row.get('road_age', 0.5) > 0.4) or
            (temp > 42 and p_open > 0)
        ))
        label_sewage_overflow.append(int(
            new_sewage >= 1 or
            (rain > 8 and s_open > 0 and drain < 0.4) or
            (humid > 85 and s_open > 1)
        ))
        label_garbage_flood.append(int(
            new_garbage >= 1 or
            (rain > 6 and g_open > 0) or
            (temp > 38 and g_open > 1)
        ))
        label_elec_hazard.append(int(
            new_elec >= 1 or
            (code >= 95 and e_open > 0) or
            (gust > 50 and e_open > 0) or
            (temp > 44 and e_open > 0)
        ))

        # ── [FIRE] label_fire ─────────────────────────────────
        # Ground truth: real fire/spark/burning reports filed within 6h
        new_fire    = count_new('fire')
        fire_issues = issue_by_area.get(area, [])

        # Count spark/fire/fuel keyword hits in open issues window
        open_spark_count = 0
        open_burn_count  = 0
        open_fuel_count  = 0
        for iss in fire_issues:
            try:
                iss_dt = datetime.fromtimestamp(float(iss.get('timestamp') or 0))
            except Exception:
                continue
            if not (lookback <= iss_dt <= window_start):
                continue
            desc = str(iss.get('description', '')).lower()
            tag  = str(iss.get('tag', '')).lower()
            if tag == 'electricity' or _desc_has(desc, _SPARK_KW):
                open_spark_count += 1
            if _desc_has(desc, _BURN_KW) or (tag == 'garbage' and
                    _desc_has(desc, {'burn','fire','smoke','flame'})):
                open_burn_count += 1
            if _desc_has(desc, _FUEL_KW):
                open_fuel_count += 1

        # Fire environment features from the weather row
        fuel_load    = float(row.get('fuel_load',    0.3))
        drought_idx  = float(row.get('drought_index',0.0))
        forest_prox  = float(row.get('forest_prox',  0.1))
        power_dist   = float(row.get('power_dist',   0.5))
        petrol_risk  = float(row.get('petrol_risk',  0.3))
        consec_dry   = int(row.get('consec_dry_days', 0))
        solar        = float(row.get('solar_rad',    0.0))
        soil         = float(row.get('soil_moisture', 0.3))

        heat_now     = temp >= 40
        hot_dry_wind = temp >= 38 and humid < 35 and gust > 20
        rain_now     = rain > 2   # suppressor
        thunder_now  = code >= 95

        # Label = 1 if any of these conditions hold:
        fire_label = int(
            # ── Real citizen reports (highest quality signal) ──
            new_fire >= 1 or                              # direct fire report filed
            (new_elec >= 1 and _desc_has(
                ' '.join(str(i.get('description','')) for i in fire_issues),
                _SPARK_KW)) or                            # spark + new elec complaint

            # ── Heatwave + ignition source ─────────────────────
            (heat_now and open_spark_count >= 1 and not rain_now) or
            (heat_now and open_burn_count  >= 1 and not rain_now) or
            (heat_now and petrol_risk > 0.6 and open_spark_count >= 1 and not rain_now) or

            # ── Dry weather + vegetation + spark ──────────────
            (consec_dry >= 5 and fuel_load > 0.4 and open_spark_count >= 1 and not rain_now) or
            (drought_idx > 0.3 and forest_prox > 0.4 and hot_dry_wind and not rain_now) or

            # ── Heatwave + open burning ────────────────────────
            (heat_now and open_burn_count >= 1 and fuel_load > 0.3 and not rain_now) or

            # ── Lightning + dry vegetation ─────────────────────
            (thunder_now and fuel_load > 0.5 and consec_dry >= 3 and not rain_now) or

            # ── High solar + dry + power infrastructure ────────
            (solar > 600 and soil < 0.15 and power_dist > 0.6 and
             open_spark_count >= 1 and not rain_now)
        )

        label_fire.append(fire_label)

        if idx % 10000 == 0:
            pct = idx * 100 // len(df_weather)
            print(f"  {pct}% done...")

    # Assign all columns
    df_weather['open_water']      = open_water_list
    df_weather['open_sewage']     = open_sewage_list
    df_weather['open_pothole']    = open_pothole_list
    df_weather['open_garbage']    = open_garbage_list
    df_weather['open_elec']       = open_elec_list
    df_weather['complaint_vel']   = complaint_vel_list

    df_weather['label_flood']           = label_flood
    df_weather['label_pothole_worsen']  = label_pothole_worsen
    df_weather['label_sewage_overflow'] = label_sewage_overflow
    df_weather['label_garbage_flood']   = label_garbage_flood
    df_weather['label_elec_hazard']     = label_elec_hazard
    df_weather['label_fire']            = label_fire    # [FIRE]

    return df_weather


def main():
    weather_path = 'data/weather_history.csv'
    if not os.path.exists(weather_path):
        print("ERROR: Run download_training_data.py first")
        return

    print(f"Loading weather data from {weather_path}...")
    df = pd.read_csv(weather_path)
    print(f"Loaded {len(df):,} rows")

    issues = load_issues_from_postgres()
    df     = create_labels(df, issues)

    out = 'data/labelled_training_data.csv'
    df.to_csv(out, index=False)

    print(f"\n{'='*50}")
    print(f"Labelled dataset: {len(df):,} rows")
    print(f"\nLabel distribution:")
    for label in ['label_flood','label_pothole_worsen',
                  'label_sewage_overflow','label_garbage_flood',
                  'label_elec_hazard','label_fire']:
        if label in df.columns:
            rate = df[label].mean() * 100
            print(f"  {label:<28}: {rate:.1f}% positive")
    print(f"\nSaved to {out}")


if __name__ == '__main__':
    main()