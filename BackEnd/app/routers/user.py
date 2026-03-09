from fastapi import APIRouter, Depends
from app.deps import require_user
from app.models import User

router = APIRouter(prefix="/user", tags=["user"])

@router.get("/dashboard")
def user_dashboard(current_user: User = Depends(require_user)):
    return {
        "message": f"Welcome {current_user.username}",
        "role": current_user.role,
        "tabs": ["Profile", "Orders", "Wishlist", "Settings", "Support"]
    }

@router.get("/orders")
def get_orders(current_user: User = Depends(require_user)):
    return {"orders": ["Order 1", "Order 2", "Order 3"]}

@router.get("/wishlist")
def get_wishlist(current_user: User = Depends(require_user)):
    return {"wishlist": ["Item 1", "Item 2"]}

@router.put("/profile")
def update_profile(current_user: User = Depends(require_user)):
    return {"message": "Profile updated"}

@router.get("/support")
def get_support_tickets(current_user: User = Depends(require_user)):
    return {"tickets": ["Ticket 1", "Ticket 2"]}