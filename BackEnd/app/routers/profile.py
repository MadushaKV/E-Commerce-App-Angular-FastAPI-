from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import UserProfile, UserProfileUpdate, PasswordChange
from app.deps import require_user
from app.auth import verify_password, get_password_hash

router = APIRouter(prefix="/profile", tags=["profile"])

@router.get("/me", response_model=UserProfile)
def get_my_profile(
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db)
):
    """Get current logged-in user's profile"""
    # Refresh user data from database
    user = db.query(User).filter(User.id == current_user.id).first()
    return user

@router.put("/me", response_model=UserProfile)
def update_my_profile(
    profile_data: UserProfileUpdate,
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db)
):
    """Update current user's profile"""
    user = db.query(User).filter(User.id == current_user.id).first()
    
    # Update only provided fields
    update_data = profile_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    return user

@router.post("/change-password")
def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db)
):
    """Change user password"""
    user = db.query(User).filter(User.id == current_user.id).first()
    
    # Verify current password
    if not verify_password(password_data.current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update to new password
    user.hashed_password = get_password_hash(password_data.new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}