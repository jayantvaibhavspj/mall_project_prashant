import networkx as nx
from typing import Dict, List
from sqlalchemy.orm import Session, joinedload

from app.models import Checkpoint, MapEdge, MapNode, Store
from app.schemas import (
    CheckpointOut,
    MapNodeOut,
    RouteResponseOut,
    RouteStepOut,
    StoreResultOut,
)


class RouteNotFoundError(Exception):
    """Raised when no navigable path exists between origin and destination."""


def build_mall_graph(db: Session) -> tuple[nx.Graph, Dict[int, MapNode]]:
    """Load all map nodes and edges from the database into a weighted NetworkX graph."""
    nodes = db.query(MapNode).options(joinedload(MapNode.floor)).all()
    edges = db.query(MapEdge).all()

    graph = nx.DiGraph()
    node_map: Dict[int, MapNode] = {}

    for node in nodes:
        node_map[node.id] = node
        graph.add_node(
            node.id,
            code=node.code,
            label=node.label,
            floor_id=node.floor_id,
            node_type=node.node_type,
        )

    for edge in edges:
        graph.add_edge(
            edge.from_node_id,
            edge.to_node_id,
            weight=edge.weight,
            edge_type=edge.edge_type,
        )
        if edge.bidirectional:
            graph.add_edge(
                edge.to_node_id,
                edge.from_node_id,
                weight=edge.weight,
                edge_type=edge.edge_type,
            )

    return graph, node_map


def _build_instruction(from_node: MapNode, to_node: MapNode, edge_type: str, weight: float) -> str:
    """Generate a clear, human-friendly navigation instruction for a single graph hop."""
    if edge_type == "lift":
        return f"Take the Lift from {from_node.floor.label} to {to_node.floor.label} ({to_node.label})."
    if edge_type == "escalator":
        return f"Take the Escalator from {from_node.floor.label} to {to_node.floor.label} ({to_node.label})."
    if edge_type == "stairs":
        return f"Use the Stairs from {from_node.floor.label} to {to_node.floor.label} ({to_node.label})."
    if to_node.node_type == "store":
        return f"Walk {weight:.0f}m to arrive at {to_node.label} on {to_node.floor.label}."
    return f"Walk {weight:.0f}m towards {to_node.label} ({to_node.floor.label})."


def compute_route(db: Session, checkpoint: Checkpoint, store: Store) -> RouteResponseOut:
    """Compute shortest path using Dijkstra's algorithm from a QR checkpoint to a store."""
    graph, node_map = build_mall_graph(db)
    origin_id = checkpoint.map_node_id
    dest_id = store.entrance_node_id

    if origin_id not in graph or dest_id not in graph:
        raise RouteNotFoundError("Origin checkpoint or destination store is not connected to the mall map.")

    try:
        path_ids: List[int] = nx.dijkstra_path(graph, source=origin_id, target=dest_id, weight="weight")
    except nx.NetworkXNoPath as exc:
        raise RouteNotFoundError(
            f"No walkable route found from {checkpoint.label} to {store.name}."
        ) from exc

    path_nodes_out: List[MapNodeOut] = []
    floors_traversed: List[str] = []

    for nid in path_ids:
        node = node_map[nid]
        if node.floor.code not in floors_traversed:
            floors_traversed.append(node.floor.code)
        path_nodes_out.append(
            MapNodeOut(
                id=node.id,
                floor_id=node.floor_id,
                floor_code=node.floor.code,
                floor_label=node.floor.label,
                code=node.code,
                label=node.label,
                node_type=node.node_type,
                x=node.x,
                y=node.y,
            )
        )

    steps: List[RouteStepOut] = []
    total_distance = 0.0

    for idx in range(len(path_ids) - 1):
        u = path_ids[idx]
        v = path_ids[idx + 1]
        edge_data = graph.get_edge_data(u, v)
        weight = float(edge_data.get("weight", 0.0))
        edge_type = str(edge_data.get("edge_type", "walkway"))
        total_distance += weight

        from_node = node_map[u]
        to_node = node_map[v]

        steps.append(
            RouteStepOut(
                step_number=idx + 1,
                instruction=_build_instruction(from_node, to_node, edge_type, weight),
                floor_id=to_node.floor_id,
                floor_code=to_node.floor.code,
                floor_label=to_node.floor.label,
                from_node_code=from_node.code,
                to_node_code=to_node.code,
                distance_meters=round(weight, 1),
                edge_type=edge_type,
            )
        )

    # Average indoor walking speed ~ 70 m/min (approx 1.15 m/s)
    estimated_minutes = round(max(0.5, total_distance / 70.0), 1) if total_distance > 0 else 0.0

    checkpoint_out = CheckpointOut(
        id=checkpoint.id,
        qr_code=checkpoint.qr_code,
        label=checkpoint.label,
        floor_id=checkpoint.floor_id,
        floor_number=checkpoint.floor.floor_number,
        floor_label=checkpoint.floor.label,
        floor_code=checkpoint.floor.code,
        map_node_id=checkpoint.map_node_id,
        map_node_code=checkpoint.map_node.code,
    )

    store_out = StoreResultOut(
        store_id=store.id,
        name=store.name,
        category=store.category,
        section=store.section,
        description=store.description,
        floor_id=store.floor_id,
        floor_number=store.floor.floor_number,
        floor_label=store.floor.label,
        floor_code=store.floor.code,
        entrance_node_id=store.entrance_node_id,
        entrance_node_code=store.entrance_node.code,
    )

    return RouteResponseOut(
        checkpoint=checkpoint_out,
        destination_store=store_out,
        total_distance_meters=round(total_distance, 1),
        estimated_walk_minutes=estimated_minutes,
        floors_traversed=floors_traversed,
        path_nodes=path_nodes_out,
        steps=steps,
    )
