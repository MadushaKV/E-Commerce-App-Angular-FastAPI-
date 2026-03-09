from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.deps import require_admin
from app.database import get_db
from app.models import User

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/dashboard")
def admin_dashboard(current_user: User = Depends(require_admin)):
    return {
        "message": f"Admin Dashboard - {current_user.username}",
        "role": current_user.role,
        "tabs": ["User Management", "Products", "Analytics", "Settings", "Logs"]
    }

@router.get("/users")
def list_all_users(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    GET /admin/users
    List all users (admin only).
    """
    users = db.query(User).all()
    return users

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"message": f"User {user_id} deleted"}

@router.get("/analytics")
def get_analytics(current_user: User = Depends(require_admin)):
    return {"stats": {"total_users": 100, "total_orders": 500, "revenue": 50000}}

@router.get("/logs")
def get_system_logs(current_user: User = Depends(require_admin)):
    return {"logs": ["Log entry 1", "Log entry 2", "Log entry 3"]}

@router.put("/settings")
def update_system_settings(current_user: User = Depends(require_admin)):
    return {"message": "System settings updated"}