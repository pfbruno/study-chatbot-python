"""Current public educational access policy; no billing or persistence dependency."""
from datetime import UTC, datetime


def educational_usage(*, authenticated: bool) -> dict:
    """Legacy response fields are retained while clients transition."""
    return {
        "scope": "user" if authenticated else "guest",
        "plan": "free" if authenticated else "guest",
        "usage_date": datetime.now(UTC).date().isoformat(),
        "credits_used_today": 0,
        "daily_credit_limit": None,
        "credits_remaining_today": None,
        "can_consume": True,
        "simulations_generated_today": 0,
        "questions_asked_today": 0,
        "daily_limit": None,
        "remaining_today": None,
        "can_generate": True,
        "can_ask": True,
    }


def educational_entitlements(*, authenticated: bool) -> dict:
    """Personal analytics require an account, never a paid subscription."""
    return {
        "plan": "free" if authenticated else "guest",
        "is_pro": False,
        "can_access_advanced_analytics": authenticated,
        "can_access_critical_questions": authenticated,
        "can_access_smart_insights": authenticated,
        "can_generate_advanced_simulations": True,
        "can_compare_simulados_vs_provas": authenticated,
    }
