"""
RecommendationEngine
====================
Produces role-specific priority areas + action lists from impact data.

Government actions  →  infrastructure and department focus
NGO actions         →  community preparedness and resource focus
"""
from __future__ import annotations
from typing import List, Dict, Any
from config.settings import get_alert_level, ALERT_LEVELS

# ── Action catalogue ───────────────────────────────────────────
GOV_ACTIONS: Dict[str, List[str]] = {
    'label_flood': [
        'Deploy DJB drainage teams to priority areas immediately',
        'Activate emergency dewatering pumps',
        'Inspect and clear blocked drain inlets',
        'Coordinate with Traffic Police for road diversions',
    ],
    'label_sewage_overflow': [
        'Deploy DJB sewage response teams',
        'Issue health advisory through MCD',
        'Identify alternate sewage disposal routes',
        'Alert district health officer',
    ],
    'label_elec_hazard': [
        'Put BSES on high-alert for transformer failures',
        'Inspect overhead lines in risk areas',
        'Pre-identify areas for pre-emptive load shedding',
        'Ensure fire service is on standby near substations',
    ],
    'label_pothole_worsen': [
        'Deploy PWD rapid road-repair teams',
        'Mark and barricade critical road hazards',
        'Divert heavy vehicles from high-risk corridors',
        'Coordinate with Traffic Police for flow management',
    ],
    'label_garbage_flood': [
        'Increase MCD cleaning frequency in low-drain areas',
        'Open additional waste collection points',
        'Deploy street-sweeping teams post-rain',
    ],
    'label_fire': [
        'Put Delhi Fire Service on standby — high alert',
        'Alert nearest fire stations in risk zone',
        'Restrict open burning and stubble fires',
        'Check fire hydrant functionality in risk areas',
    ],
}

NGO_ACTIONS: Dict[str, List[str]] = {
    'label_flood': [
        'Activate flood shelters in priority communities',
        'Pre-position food kits, clean water, and blankets',
        'Brief and stage rescue volunteer teams',
        'Contact community leaders in low-lying areas',
    ],
    'label_sewage_overflow': [
        'Distribute hygiene kits to at-risk households',
        'Issue sanitation and health advisory to communities',
        'Coordinate with MCD for disease prevention',
        'Prepare oral rehydration and medical support',
    ],
    'label_elec_hazard': [
        'Warn communities to avoid downed power lines',
        'Identify safe assembly points away from substations',
        'Prepare first aid teams for electrical injuries',
        'Ensure shelters have backup lighting',
    ],
    'label_pothole_worsen': [
        'Alert community members to road hazards',
        'Support vulnerable residents with travel assistance',
        'Coordinate with PWD for community-priority repairs',
    ],
    'label_garbage_flood': [
        'Mobilise community volunteers for drain clearing',
        'Distribute protective gear to cleaning volunteers',
    ],
    'label_fire': [
        'Alert communities in wildfire-risk zones',
        'Pre-identify and communicate evacuation routes',
        'Pre-position water containers and basic equipment',
        'Brief medical volunteers for burns and smoke inhalation',
    ],
}

DEFAULT_ACTIONS = {
    'gov': ['Monitor all areas closely', 'Ensure teams are on standby', 'Check communications'],
    'ngo': ['Brief volunteer coordinators', 'Check shelter readiness', 'Review resource inventory'],
}


class RecommendationEngine:
    """
    Usage:
        engine = RecommendationEngine()
        rec = engine.recommend(areas, impact, role='gov')
    """

    def recommend(
        self,
        areas: List[Dict],
        impact: Dict[str, Any],
        role: str = 'gov',
    ) -> Dict[str, Any]:
        """
        Parameters
        ----------
        areas  : list of score_area() dicts, sorted by risk descending
        impact : output of ImpactEngine.compute()
        role   : 'gov' | 'ngo'

        Returns
        -------
        Complete briefing dict including priority_area, alert_level,
        actions, impact, and per-area summary.
        """
        if not areas:
            return self._empty_briefing(role, impact)

        # Top area by overall risk
        top = max(areas, key=lambda a: a.get('overall_risk', 0))
        top_label = top.get('top_risk', 'label_flood')
        score     = top.get('overall_risk', 0)
        tti_mins  = top.get('time_to_impact_mins', 60)

        alert_level  = get_alert_level(score)
        confidence   = min(98, round(70 + score * 0.28))
        prep_hours   = round(max(0.5, (tti_mins - 30) / 60), 1)

        # Role-specific actions
        action_map = GOV_ACTIONS if role == 'gov' else NGO_ACTIONS
        actions    = action_map.get(top_label, DEFAULT_ACTIONS.get(role, []))[:4]

        # Brief summary of top 5 areas
        area_summary = [
            {
                'area':        a.get('area', ''),
                'risk':        a.get('overall_risk', 0),
                'alert_level': get_alert_level(a.get('overall_risk', 0)),
                'top_hazard':  a.get('top_risk', ''),
                'time_to_impact_mins': a.get('time_to_impact_mins', 60),
                'people_at_risk': a.get('people_at_risk', 0),
            }
            for a in sorted(areas, key=lambda x: x.get('overall_risk', 0), reverse=True)[:5]
        ]

        return {
            'priority_area':      top.get('area', ''),
            'priority_lat':       top.get('lat', 0),
            'priority_lng':       top.get('lng', 0),
            'alert_level':        alert_level,
            'confidence':         confidence,
            'top_hazard':         top_label,
            'top_score':          score,
            'preparation_hours':  prep_hours,
            'actions':            actions,
            'impact':             impact,
            'areas':              area_summary,
        }

    def _empty_briefing(self, role: str, impact: Dict) -> Dict:
        return {
            'priority_area': None,
            'alert_level': 'Forecast',
            'confidence': 70,
            'preparation_hours': 24,
            'actions': DEFAULT_ACTIONS.get(role, []),
            'impact': impact,
            'areas': [],
        }
