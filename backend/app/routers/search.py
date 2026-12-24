from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ProductResultOut, StoreResultOut, UnifiedSearchOut
from app.services.search_service import (
    get_available_categories,
    search_products,
    search_stores,
)

router = APIRouter(prefix="/api/search", tags=["Search"])


@router.get("/products", response_model=List[ProductResultOut])
def search_products_endpoint(
    q: str = Query(default="", description="Product name, brand, color, or size"),
    category: Optional[str] = Query(default=None),
    floor_code: Optional[str] = Query(default=None),
    max_price: Optional[float] = Query(default=None, ge=0),
    in_stock_only: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    """Search for products across all mall stores."""
    return search_products(
        db=db,
        query=q,
        category=category,
        floor_code=floor_code,
        max_price=max_price,
        in_stock_only=in_stock_only,
    )


@router.get("/stores", response_model=List[StoreResultOut])
def search_stores_endpoint(
    q: str = Query(default="", description="Store name, category, or section"),
    category: Optional[str] = Query(default=None),
    floor_code: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """Search for stores inside the mall."""
    return search_stores(
        db=db,
        query=q,
        category=category,
        floor_code=floor_code,
    )


@router.get("", response_model=UnifiedSearchOut)
def unified_search_endpoint(
    q: str = Query(default=""),
    category: Optional[str] = Query(default=None),
    floor_code: Optional[str] = Query(default=None),
    max_price: Optional[float] = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    """Search both products and stores in one call, plus return available categories."""
    return UnifiedSearchOut(
        query=q,
        products=search_products(
            db=db,
            query=q,
            category=category,
            floor_code=floor_code,
            max_price=max_price,
        ),
        stores=search_stores(
            db=db,
            query=q,
            category=category,
            floor_code=floor_code,
        ),
        categories=get_available_categories(db),
    )
