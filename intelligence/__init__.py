"""
intelligence/ — new layer that sits on top of core/engine.py.

Turns raw ML risk scores into operational decisions.

  ImpactEngine          →  infrastructure + community impact per role
  RecommendationEngine  →  priority area + actions per role
  PreparednessScorer    →  readiness score for NGOs
"""
from intelligence.impact_engine import ImpactEngine
from intelligence.recommendation_engine import RecommendationEngine
from intelligence.preparedness import PreparednessScorer

__all__ = ['ImpactEngine', 'RecommendationEngine', 'PreparednessScorer']
