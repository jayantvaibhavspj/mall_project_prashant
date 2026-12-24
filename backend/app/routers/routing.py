from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Checkpoint, Store
from app.schemas import RouteRequest, RouteResponseOut
from app.services.routing_service import RouteNotFoundError, compute_route

router = APIRouter(prefix="/api/route", tags=["Indoor Routing"])


def _resolve_and_compute(db: Session, checkpoint_qr: str, store_id: int) -> RouteResponseOut:
    normalized_qr = checkpoint_qr.strip().upper()
    checkpoint = (
        db.query(Checkpoint)
        .options(joinedload(Checkpoint.floor), joinedload(Checkpoint.map_node))
        .filter(Checkpoint.qr_code == normalized_qr)
        .first()
    )
    if not checkpoint:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown QR checkpoint '{checkpoint_qr}'. Please select or scan a valid mall QR checkpoint.",
        )

    store = (
        db.query(Store)
        .options(joinedload(Store.floor), joinedload(Store.entrance_node))
        .filter(Store.id == store_id)
        .first()
    )
    if not store:
        raise HTTPException(status_code=404, detail=f"Store with id {store_id} was not found.")

    try:
        return compute_route(db=db, checkpoint=checkpoint, store=store)
    except RouteNotFoundError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("", response_model=RouteResponseOut)
def calculate_route_post(payload: RouteRequest, db: Session = Depends(get_db)):
    """Calculate the shortest indoor route from a QR checkpoint to a destination store."""
    return _resolve_and_compute(db, payload.checkpoint_qr, payload.store_id)


@router.get("", response_model=RouteResponseOut)
def calculate_route_get(
    checkpoint_qr: str = Query(..., description="Scanned QR checkpoint code"),
    store_id: int = Query(..., description="Destination store ID"),
    db: Session = Depends(get_db),
):
    """Calculate the shortest indoor route (GET convenience endpoint)."""
    return _resolve_and_compute(db, checkpoint_qr, store_id)
