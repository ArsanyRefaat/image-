"""
Helper called by api.py to persist each analysis result to the Django DB.

Usage in api.py:
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "django_db"))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dermastation.settings")
    import django; django.setup()
    from save_result import save_analysis_result
"""

import django
import os

if not django.conf.settings.configured:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dermastation.settings")
    django.setup()

from skin_analysis.models import SkinAnalysis  # noqa: E402


ISSUE_THRESHOLD = 0.5


def save_analysis_result(api_response: dict, image_path: str | None = None) -> SkinAnalysis:
    """
    Converts the FastAPI /api/analyze JSON response and saves it to the DB.

    Expected api_response shape:
        {
            "skin_type": "oily",
            "skin_type_confidence": 0.93,
            "type_probs": {"dry": 0.02, "normal": 0.05, "oily": 0.93},
            "issues": ["acne", "large_pores"],
            "issue_scores": {"acne": 0.87, "dark_spots": 0.12,
                             "wrinkles": 0.05, "redness": 0.10, "large_pores": 0.76}
        }
    """
    type_probs = api_response.get("type_probs", {})
    issue_scores = api_response.get("issue_scores", {})
    detected = set(api_response.get("issues", []))

    analysis = SkinAnalysis.objects.create(
        skin_type=api_response["skin_type"],
        skin_type_confidence=api_response["skin_type_confidence"],
        prob_dry=type_probs.get("dry", 0.0),
        prob_normal=type_probs.get("normal", 0.0),
        prob_oily=type_probs.get("oily", 0.0),
        has_acne="acne" in detected,
        has_dark_spots="dark_spots" in detected,
        has_wrinkles="wrinkles" in detected,
        has_redness="redness" in detected,
        has_large_pores="large_pores" in detected,
        score_acne=issue_scores.get("acne", 0.0),
        score_dark_spots=issue_scores.get("dark_spots", 0.0),
        score_wrinkles=issue_scores.get("wrinkles", 0.0),
        score_redness=issue_scores.get("redness", 0.0),
        score_large_pores=issue_scores.get("large_pores", 0.0),
    )
    return analysis
