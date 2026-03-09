from fastapi import APIRouter, Depends
from typing import List
from app.deps import get_current_user, require_guest_or_above
from app.models import User

router = APIRouter(prefix="/products", tags=["products"])

@router.get("/")
def list_products():
    """Public endpoint - no auth required"""
    return [
        {"id": 1, "name": "Product A", "price": 100},
        {"id": 2, "name": "Product B", "price": 200},
    ]

@router.get("/{product_id}")
def get_product(product_id: int):
    """Public endpoint - no auth required"""
    return {"id": product_id, "name": f"Product {product_id}", "price": 150}

@router.post("/{product_id}/review")
def add_review(
    product_id: int,
    current_user: User = Depends(require_guest_or_above)
):
    """Only authenticated users (guest+) can add reviews"""
    return {"message": f"Review added for product {product_id} by {current_user.username}"}