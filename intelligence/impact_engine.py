"""
ImpactEngine
============
Converts raw area risk scores from core/engine.py into role-specific
impact estimates. No ML here — rule-based calculation from risk scores,
area metadata (DELHI_AREAS), and population data (AREA_POPULATION).

Role = gov  →  infrastructure impact (roads, hospitals, substations)
Role = ngo  →  humanitarian impact   (families, volunteers, resources)
"""
from __future__ import annotations
from typing import List, Dict, Any
from config.settings import get_alert_level

# ── Label-to-department mapping ────────────────────────────────
LABEL_TO_DEPT = {
    'label_flood':          'DJB',
    'label_sewage_overflow': 'DJB',
    'label_elec_hazard':    'BSES',
    'label_pothole_worsen': 'PWD',
    'label_garbage_flood':  'MCD',
    'label_fire':           'Fire Service',
}

# ── Road impact estimate per risk tier (per area) ──────────────
ROADS_BY_RISK = {'Emergency': 8, 'Warning': 4, 'Watch': 2, 'Forecast': 0}


class ImpactEngine:
    """
    Usage:
        engine = ImpactEngine()
        impact = engine.compute(prediction_result['areas'], role='gov')
    """

    def compute(self, areas: List[Dict], role: str = 'gov') -> Dict[str, Any]:
        """
        Parameters
        ----------
        areas : list of score_area() dicts from run_full_prediction()
        role  : 'gov' | 'ngo'

        Returns
        -------
        Role-specific impact dict ready to be returned by the briefing API.
        """
        high_risk = [a for a in areas if a.get('overall_risk', 0) >= 25]
        if not high_risk:
            return self._empty_impact(role)

        if role == 'gov':
            return self._gov_impact(high_risk)
        elif role == 'ngo':
            return self._ngo_impact(high_risk, areas)
        return self._empty_impact(role)

    # ── Government impact ──────────────────────────────────────

    def _gov_impact(self, high_risk: List[Dict]) -> Dict[str, Any]:
        roads_affected   = 0
        hospitals_at_risk = 0
        substations_at_risk = 0
        schools_at_risk  = 0
        departments_needed = set()

        for area in high_risk:
            level  = get_alert_level(area['overall_risk'])
            top    = area.get('top_risk', '')

            # Roads
            roads_affected += ROADS_BY_RISK.get(level, 0)

            # Critical infrastructure (rough estimates until static JSON loaded)
            if level in ('Emergency', 'Warning'):
                meta = area.get('_meta', {})
                drain = meta.get('drain', 2) if meta else 2
                if drain <= 1:
                    hospitals_at_risk  += 1
                    substations_at_risk += 1
                    schools_at_risk     += 1

            # Departments
            dept = LABEL_TO_DEPT.get(top)
            if dept:
                departments_needed.add(dept)
            # Flood also needs Traffic and MCD
            if 'flood' in top or 'sewage' in top:
                departments_needed.add('Traffic Police')

        return {
            'roads_affected':     roads_affected,
            'hospitals_at_risk':  hospitals_at_risk,
            'substations_at_risk': substations_at_risk,
            'schools_at_risk':    schools_at_risk,
            'departments_needed': sorted(departments_needed),
            'high_risk_areas':    len(high_risk),
        }

    # ── NGO / humanitarian impact ──────────────────────────────

    def _ngo_impact(self, high_risk: List[Dict], all_areas: List[Dict]) -> Dict[str, Any]:
        # Try to import AREA_POPULATION from existing engine
        try:
            from core.engine import AREA_POPULATION
        except ImportError:
            AREA_POPULATION = {}

        DEFAULT_POP = 150_000

        total_people  = 0
        total_families = 0
        vulnerable     = 0

        for area in high_risk:
            name    = area.get('area', '')
            pop     = AREA_POPULATION.get(name, DEFAULT_POP)
            risk_pct = area['overall_risk'] / 100
            affected = round(pop * risk_pct * 0.4)   # 40% of zone at given risk level

            total_people   += affected
            total_families += affected // 4
            vulnerable     += round(affected * 0.25)  # 25% estimated vulnerable

        communities      = len(high_risk)
        duration_hours   = 6
        volunteers_needed = max(4, communities * 6)
        shelters_needed  = max(1, communities // 2)

        return {
            'people_at_risk':      total_people,
            'families_at_risk':    total_families,
            'vulnerable_people':   vulnerable,
            'communities_affected': communities,
            'shelters_needed':     shelters_needed,
            'volunteers_needed':   volunteers_needed,
            'resources': {
                'food_kits':      round(total_families * 0.8),
                'water_liters':   round(total_people * duration_hours * 0.5),
                'medicine_kits':  round(total_people * 0.05),
                'blankets':       round(total_families * 0.3),
            },
        }

    def _empty_impact(self, role: str) -> Dict:
        if role == 'gov':
            return {'roads_affected': 0, 'hospitals_at_risk': 0,
                    'departments_needed': [], 'high_risk_areas': 0}
        return {'people_at_risk': 0, 'families_at_risk': 0,
                'volunteers_needed': 0, 'resources': {}}
