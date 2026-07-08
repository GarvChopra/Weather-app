"""
PreparednessScorer
==================
Computes a readiness score (0–100) for NGO portals.
Inputs come from the NGO's own operational data — not from weather.

This score answers: "Are we ready for today's risk?"
It is displayed in the Preparedness Widget.
"""
from __future__ import annotations
from typing import Dict, Any


class PreparednessScorer:
    """
    Usage:
        scorer = PreparednessScorer()

        # Pass current NGO resource status
        status = {
            'shelters_ready':    2,   # number of shelters activated
            'shelters_needed':   3,   # from ImpactEngine
            'volunteers_on_call': 18,
            'volunteers_needed': 24,  # from ImpactEngine
            'food_kits_stocked': 600,
            'food_kits_needed':  820, # from ImpactEngine
            'medicine_kits_stocked': 40,
            'medicine_kits_needed':  60,
        }
        result = scorer.score(status)
    """

    # Component weights
    WEIGHTS = {
        'shelters':   0.35,
        'volunteers': 0.30,
        'food':       0.20,
        'medicine':   0.15,
    }

    def score(self, status: Dict[str, Any]) -> Dict[str, Any]:
        """
        Returns overall preparedness score + per-component breakdown + gaps.
        """
        components = self._compute_components(status)
        overall    = round(sum(
            components[k]['score'] * self.WEIGHTS[k]
            for k in self.WEIGHTS
        ))

        gaps = [
            comp_data['gap_message']
            for comp_data in components.values()
            if comp_data.get('gap_message')
        ]

        return {
            'overall_score': overall,
            'components':    components,
            'gaps':          gaps,
            'status':        self._status_label(overall),
            'ready':         overall >= 80,
        }

    def _compute_components(self, s: Dict) -> Dict:
        def pct(have, need):
            if not need: return 100
            return min(100, round(have / need * 100))

        shelter_pct  = pct(s.get('shelters_ready', 0),    s.get('shelters_needed', 1))
        vol_pct      = pct(s.get('volunteers_on_call', 0), s.get('volunteers_needed', 1))
        food_pct     = pct(s.get('food_kits_stocked', 0),  s.get('food_kits_needed', 1))
        medicine_pct = pct(s.get('medicine_kits_stocked',0), s.get('medicine_kits_needed', 1))

        return {
            'shelters': {
                'score':       shelter_pct,
                'label':       f"{s.get('shelters_ready',0)} of {s.get('shelters_needed',0)} ready",
                'gap_message': f"Open {s['shelters_needed'] - s.get('shelters_ready',0)} more shelters"
                               if shelter_pct < 80 else None,
            },
            'volunteers': {
                'score':       vol_pct,
                'label':       f"{s.get('volunteers_on_call',0)} of {s.get('volunteers_needed',0)} on call",
                'gap_message': f"Need {s['volunteers_needed'] - s.get('volunteers_on_call',0)} more volunteers"
                               if vol_pct < 80 else None,
            },
            'food': {
                'score':       food_pct,
                'label':       f"{s.get('food_kits_stocked',0)} of {s.get('food_kits_needed',0)} food kits",
                'gap_message': f"Restock {s['food_kits_needed'] - s.get('food_kits_stocked',0)} food kits"
                               if food_pct < 80 else None,
            },
            'medicine': {
                'score':       medicine_pct,
                'label':       f"{s.get('medicine_kits_stocked',0)} of {s.get('medicine_kits_needed',0)} kits",
                'gap_message': f"Restock {s['medicine_kits_needed'] - s.get('medicine_kits_stocked',0)} medicine kits"
                               if medicine_pct < 80 else None,
            },
        }

    def _status_label(self, score: int) -> str:
        if score >= 90: return 'Fully prepared'
        if score >= 75: return 'Mostly ready'
        if score >= 50: return 'Partially ready'
        return 'Not ready — action required'
