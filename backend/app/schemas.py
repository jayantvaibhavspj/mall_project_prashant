from typing import List, Optional
from pydantic import BaseModel


class MallOut(BaseModel):
    id: int
    name: str
    city: str
    address: str

    class Config:
        from_attributes = True


class FloorOut(BaseModel):
    id: int
    mall_id: int
    floor_number: int
    label: str
    code: str
    map_width: int
    map_height: int

    class Config:
        from_attributes = True


class MapNodeOut(BaseModel):
    id: int
    floor_id: int
    floor_code: Optional[str] = None
    floor_label: Optional[str] = None
    code: str
    label: str
    node_type: str
    x: float
    y: float

    class Config:
        from_attributes = True


class MapEdgeOut(BaseModel):
    id: int
    from_node_id: int
    to_node_id: int
    weight: float
    edge_type: str
    bidirectional: bool

    class Config:
        from_attributes = True


class FloorMapOut(BaseModel):
    floor: FloorOut
    nodes: List[MapNodeOut]
    edges: List[MapEdgeOut]


class StoreResultOut(BaseModel):
    store_id: int
    name: str
    category: str
    section: str
    description: str
    floor_id: int
    floor_number: int
    floor_label: str
    floor_code: str
    entrance_node_id: int
    entrance_node_code: str


class ProductResultOut(BaseModel):
    product_id: int
    name: str
    category: str
    brand: str
    size: str
    color: str
    description: str
    price: float
    quantity: int
    in_stock: bool
    store_id: int
    store_name: str
    section: str
    floor_id: int
    floor_number: int
    floor_label: str
    floor_code: str
    entrance_node_id: int


class UnifiedSearchOut(BaseModel):
    query: str
    products: List[ProductResultOut]
    stores: List[StoreResultOut]
    categories: List[str]


class CheckpointOut(BaseModel):
    id: int
    qr_code: str
    label: str
    floor_id: int
    floor_number: int
    floor_label: str
    floor_code: str
    map_node_id: int
    map_node_code: str


class RouteRequest(BaseModel):
    checkpoint_qr: str
    store_id: int


class RouteStepOut(BaseModel):
    step_number: int
    instruction: str
    floor_id: int
    floor_code: str
    floor_label: str
    from_node_code: str
    to_node_code: str
    distance_meters: float
    edge_type: str


class RouteResponseOut(BaseModel):
    checkpoint: CheckpointOut
    destination_store: StoreResultOut
    total_distance_meters: float
    estimated_walk_minutes: float
    floors_traversed: List[str]
    path_nodes: List[MapNodeOut]
    steps: List[RouteStepOut]
