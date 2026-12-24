from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Floor, Mall, MapEdge, MapNode
from app.schemas import FloorMapOut, FloorOut, MallOut, MapEdgeOut, MapNodeOut

router = APIRouter(prefix="/api", tags=["Malls & Floors"])


@router.get("/malls", response_model=List[MallOut])
def list_malls(db: Session = Depends(get_db)):
    """Return all configured malls."""
    return db.query(Mall).order_by(Mall.id).all()


@router.get("/malls/{mall_id}/floors", response_model=List[FloorOut])
def list_mall_floors(mall_id: int, db: Session = Depends(get_db)):
    """Return floors for a given mall ordered by floor_number."""
    mall = db.query(Mall).filter(Mall.id == mall_id).first()
    if not mall:
        raise HTTPException(status_code=404, detail="Mall not found.")
    return (
        db.query(Floor)
        .filter(Floor.mall_id == mall_id)
        .order_by(Floor.floor_number)
        .all()
    )


@router.get("/floors/{floor_id}/map", response_model=FloorMapOut)
def get_floor_map(floor_id: int, db: Session = Depends(get_db)):
    """Return the digital floor map nodes and intra-floor edges for visualization."""
    floor = db.query(Floor).filter(Floor.id == floor_id).first()
    if not floor:
        raise HTTPException(status_code=404, detail="Floor not found.")

    nodes = db.query(MapNode).filter(MapNode.floor_id == floor_id).all()
    node_ids = {n.id for n in nodes}

    edges = (
        db.query(MapEdge)
        .filter(MapEdge.from_node_id.in_(node_ids), MapEdge.to_node_id.in_(node_ids))
        .all()
        if node_ids
        else []
    )

    nodes_out = [
        MapNodeOut(
            id=n.id,
            floor_id=n.floor_id,
            floor_code=floor.code,
            floor_label=floor.label,
            code=n.code,
            label=n.label,
            node_type=n.node_type,
            x=n.x,
            y=n.y,
        )
        for n in nodes
    ]

    return FloorMapOut(
        floor=FloorOut.model_validate(floor),
        nodes=nodes_out,
        edges=[MapEdgeOut.model_validate(e) for e in edges],
    )
