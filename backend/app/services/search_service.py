import re
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload

from app.models import Floor, Inventory, Product, Store
from app.schemas import ProductResultOut, StoreResultOut


def normalize_text(value: str) -> str:
    """Lowercase and collapse whitespace/punctuation for reliable matching."""
    cleaned = re.sub(r"[^a-z0-9\s]+", " ", (value or "").lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def _score_tokens(tokens: List[str], haystack: str, exact_field: str = "") -> int:
    """Score how closely a normalized haystack matches query tokens."""
    if not tokens:
        return 1
    score = 0
    if exact_field and " ".join(tokens) == exact_field:
        score += 50
    for token in tokens:
        if token in haystack:
            score += 10
            if exact_field and token in exact_field:
                score += 5
    return score


def search_products(
    db: Session,
    query: str = "",
    category: Optional[str] = None,
    floor_code: Optional[str] = None,
    max_price: Optional[float] = None,
    in_stock_only: bool = True,
) -> List[ProductResultOut]:
    """Search products across stores with normalization, filters, and relevance ranking."""
    norm_q = normalize_text(query)
    tokens = norm_q.split() if norm_q else []

    rows = (
        db.query(Inventory)
        .join(Product, Inventory.product_id == Product.id)
        .join(Store, Inventory.store_id == Store.id)
        .join(Floor, Store.floor_id == Floor.id)
        .options(
            joinedload(Inventory.product),
            joinedload(Inventory.store).joinedload(Store.floor),
        )
        .all()
    )

    scored_results: List[tuple[int, ProductResultOut]] = []
    norm_cat = normalize_text(category) if category else ""
    norm_floor = normalize_text(floor_code) if floor_code else ""

    for inv in rows:
        product = inv.product
        store = inv.store
        floor = store.floor

        if in_stock_only and not inv.in_stock:
            continue
        if max_price is not None and inv.price > max_price:
            continue
        if norm_cat and normalize_text(product.category) != norm_cat:
            continue
        if norm_floor and normalize_text(floor.code) != norm_floor:
            continue

        haystack = " ".join(
            [
                product.normalized_name,
                normalize_text(product.category),
                normalize_text(product.brand),
                normalize_text(product.color),
                normalize_text(product.size),
                store.normalized_name,
                normalize_text(product.description),
            ]
        )

        if tokens and not all(tok in haystack for tok in tokens):
            continue

        score = _score_tokens(tokens, haystack, product.normalized_name)
        scored_results.append(
            (
                score,
                ProductResultOut(
                    product_id=product.id,
                    name=product.name,
                    category=product.category,
                    brand=product.brand,
                    size=product.size,
                    color=product.color,
                    description=product.description,
                    price=inv.price,
                    quantity=inv.quantity,
                    in_stock=inv.in_stock,
                    store_id=store.id,
                    store_name=store.name,
                    section=store.section,
                    floor_id=floor.id,
                    floor_number=floor.floor_number,
                    floor_label=floor.label,
                    floor_code=floor.code,
                    entrance_node_id=store.entrance_node_id,
                ),
            )
        )

    scored_results.sort(key=lambda item: (-item[0], item[1].price, item[1].name))
    return [item[1] for item in scored_results]


def search_stores(
    db: Session,
    query: str = "",
    category: Optional[str] = None,
    floor_code: Optional[str] = None,
) -> List[StoreResultOut]:
    """Search stores by name, category, section, or floor."""
    norm_q = normalize_text(query)
    tokens = norm_q.split() if norm_q else []
    norm_cat = normalize_text(category) if category else ""
    norm_floor = normalize_text(floor_code) if floor_code else ""

    stores = (
        db.query(Store)
        .join(Floor, Store.floor_id == Floor.id)
        .options(joinedload(Store.floor), joinedload(Store.entrance_node))
        .all()
    )

    scored: List[tuple[int, StoreResultOut]] = []
    for store in stores:
        floor = store.floor
        if norm_cat and normalize_text(store.category) != norm_cat:
            continue
        if norm_floor and normalize_text(floor.code) != norm_floor:
            continue

        haystack = " ".join(
            [
                store.normalized_name,
                normalize_text(store.category),
                normalize_text(store.section),
                normalize_text(store.description),
                normalize_text(floor.label),
            ]
        )

        if tokens and not all(tok in haystack for tok in tokens):
            continue

        score = _score_tokens(tokens, haystack, store.normalized_name)
        scored.append(
            (
                score,
                StoreResultOut(
                    store_id=store.id,
                    name=store.name,
                    category=store.category,
                    section=store.section,
                    description=store.description,
                    floor_id=floor.id,
                    floor_number=floor.floor_number,
                    floor_label=floor.label,
                    floor_code=floor.code,
                    entrance_node_id=store.entrance_node_id,
                    entrance_node_code=store.entrance_node.code,
                ),
            )
        )

    scored.sort(key=lambda item: (-item[0], item[1].floor_number, item[1].name))
    return [item[1] for item in scored]


def get_available_categories(db: Session) -> List[str]:
    """Return sorted distinct product and store categories."""
    product_cats = [row[0] for row in db.query(Product.category).distinct().all()]
    store_cats = [row[0] for row in db.query(Store.category).distinct().all()]
    return sorted(set(product_cats + store_cats))
