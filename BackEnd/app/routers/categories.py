from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Category

router = APIRouter(prefix="/categories", tags=["categories"])

@router.post("/")
async def create_category(
    name: str = Form(...),
    description: str = Form(None),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    # Handle image if uploaded
    image_url = None
    if image:
        # Save file locally (simple way)
        import shutil
        from pathlib import Path
        
        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)
        
        file_path = upload_dir / image.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        
        image_url = f"/uploads/{image.filename}"
    
    # Save to database
    new_category = Category(
        name=name,
        description=description,
        image_url=image_url
    )
    db.add(new_category)
    db.commit()
    
    return {"message": "Category created", "name": name}