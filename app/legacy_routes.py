"""Explicitly retired endpoints; no database or external-service side effects."""

from fastapi import APIRouter, HTTPException

router = APIRouter(tags=["legacy"], include_in_schema=False)


@router.patch("/billing/plan")
def retired_plan_update() -> None:
    raise HTTPException(status_code=410, detail="Alteração direta de plano desativada.")


@router.get("/history")
def retired_global_history() -> None:
    raise HTTPException(status_code=410, detail="Histórico global desativado.")


@router.post("/v2/admin/import/enem/{year}")
def retired_public_import(year: int) -> None:
    raise HTTPException(status_code=410, detail="Importação HTTP desativada.")
