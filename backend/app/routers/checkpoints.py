from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Checkpoint
from app.schemas import CheckpointOut

router = APIRouter(prefix="/api/checkpoints", tags=["QR Checkpoints"])


def _to_checkpoint_out(cp: Checkpoint) -> CheckpointOut:
    return CheckpointOut(
        id=cp.id,
        qr_code=cp.qr_code,
        label=cp.label,
        floor_id=cp.floor_id,
        floor_number=cp.floor.floor_number,
        floor_label=cp.floor.label,
        floor_code=cp.floor.code,
        map_node_id=cp.map_node_id,
        map_node_code=cp.map_node.code,
    )


@router.get("", response_model=List[CheckpointOut])
def list_checkpoints(db: Session = Depends(get_db)):
    """List all active QR checkpoints in the mall."""
    checkpoints = (
        db.query(Checkpoint)
        .options(joinedload(Checkpoint.floor), joinedload(Checkpoint.map_node))
        .order_by(Checkpoint.floor_id, Checkpoint.id)
        .all()
    )
    return [_to_checkpoint_out(cp) for cp in checkpoints]


@router.get("/{qr_code}", response_model=CheckpointOut)
def resolve_checkpoint(qr_code: str, db: Session = Depends(get_db)):
    """Resolve a scanned QR code string to its floor and map node."""
    normalized_qr = qr_code.strip().upper()
    cp = (
        db.query(Checkpoint)
        .options(joinedload(Checkpoint.floor), joinedload(Checkpoint.map_node))
        .filter(Checkpoint.qr_code == normalized_qr)
        .first()
    )
    if not cp:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown or invalid QR checkpoint '{qr_code}'. Please scan a valid SmartMall QR sign.",
        )
    return _to_checkpoint_out(cp)
