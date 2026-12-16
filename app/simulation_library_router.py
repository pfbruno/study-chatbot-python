import hashlib
from datetime import UTC, datetime
from typing import Literal

from fastapi import APIRouter, Header, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator

from app.educational_access import educational_usage
from app.database import (
    get_guest_usage,
    get_user_by_token,
    get_user_usage,
    increment_guest_simulation_usage,
    increment_user_simulation_usage,
    record_hook_activity_event,
)
from app.simulations import (
    generate_library_simulation,
    get_ready_simulation_library,
    submit_library_simulation,
)

router = APIRouter(tags=["simulation-library"])

FREE_DAILY_SIMULATION_LIMIT = 3
GUEST_DAILY_SIMULATION_LIMIT = 1


class LibrarySimulationGenerateRequest(BaseModel):
    seed: int | None = None


class LibrarySimulationSubmission(BaseModel):
    exam_type: str = Field(..., min_length=1)
    question_refs: list[str] = Field(..., min_length=1)
    answers: list[str | None] = Field(..., min_length=1)

    @field_validator("exam_type")
    @classmethod
    def validate_exam_type(cls, value: str) -> str:
        normalized = value.strip().lower()
        if not normalized:
            raise ValueError("exam_type não pode ser vazio.")
        return normalized

    @field_validator("question_refs")
    @classmethod
    def validate_question_refs(cls, value: list[str]) -> list[str]:
        sanitized = [item.strip() for item in value if isinstance(item, str) and item.strip()]
        if not sanitized:
            raise ValueError("question_refs não pode ser vazio.")
        return sanitized


def _now_utc() -> datetime:
    return datetime.now(UTC)


def _today_str() -> str:
    return _now_utc().date().isoformat()


def _extract_bearer_token(authorization: str | None) -> str | None:
    if not authorization:
        return None

    prefix = "Bearer "
    if not authorization.startswith(prefix):
        return None

    token = authorization[len(prefix):].strip()
    return token or None


def _parse_iso_datetime(value: str | None) -> datetime | None:
    if not value:
        return None

    try:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=UTC)
        return parsed
    except (TypeError, ValueError):
        return None


def _serialize_user(user: dict) -> dict:
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "email_verified": bool(user.get("email_verified", 0)),
        "plan": user.get("plan", "free"),
        "subscription_status": user.get("subscription_status", "inactive"),
        "current_period_end": user.get("current_period_end"),
        "is_active": bool(user.get("is_active", 1)),
        "created_at": user.get("created_at"),
        "updated_at": user.get("updated_at"),
    }


def _get_current_user(authorization: str | None) -> dict | None:
    token = _extract_bearer_token(authorization)
    if not token:
        return None
    return get_user_by_token(token)


def _get_current_user_or_401(authorization: str | None) -> dict:
    user = _get_current_user(authorization)
    if not user:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado.")
    return user


def _study_access(authorization: str | None) -> dict:
    user = _get_current_user(authorization)
    return {
        "auth_scope": "user" if user else "guest",
        "user": _serialize_user(user) if user else None,
        "usage": educational_usage(authenticated=bool(user)),
    }


@router.get("/simulados/library")
def list_ready_simulation_library(
    exam_type: str = Query(default="enem"),
) -> dict:
    try:
        return get_ready_simulation_library(exam_type=exam_type)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/simulados/library/{preset_id}/generate")
def create_ready_simulation(
    preset_id: str,
    payload: LibrarySimulationGenerateRequest,
    request: Request,
    authorization: str | None = Header(default=None),
    exam_type: str = Query(default="enem"),
) -> dict:
    usage_context = _study_access(authorization)

    try:
        simulation = generate_library_simulation(
            exam_type=exam_type,
            preset_id=preset_id,
            seed=payload.seed,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    simulation["access"] = {
        "auth_scope": usage_context["auth_scope"],
        "usage": usage_context["usage"],
        "user": usage_context["user"],
    }

    return simulation


@router.post("/simulados/library/submit")
def submit_ready_simulation(
    payload: LibrarySimulationSubmission,
    request: Request,
    authorization: str | None = Header(default=None),
) -> dict:
    try:
        result = submit_library_simulation(
            exam_type=payload.exam_type,
            question_refs=payload.question_refs,
            answers=payload.answers,
        )

        access_context = _study_access(authorization)
        access_context["credits_charged"] = 0
        result["access"] = access_context

        user = _get_current_user(authorization)
        if user:
            record_hook_activity_event(
                user_id=user["id"],
                event_type="simulation_completed",
                subject=result.get("title"),
                score_percentage=float(result.get("score_percentage", 0.0)),
                metadata={
                    "questions_answered": int(result.get("total_questions", 0)),
                    "minutes_studied": int(result.get("total_questions", 0) * 2),
                    "simulation_source": "library",
                },
            )
        return result
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
