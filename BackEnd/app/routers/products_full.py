import os
import shutil
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import or_ 

from app.database import get_db
from app.models import Product, User
from app.schemas import ProductCreate, ProductUpdate, ProductResponse, ProductListResponse
from app.deps import require_admin, require_guest_or_above

router = APIRouter(prefix="/products", tags=["products"])

# Create uploads directory
UPLOAD_DIR = "uploads/products"
os.makedirs(UPLOAD_DIR, exist_ok=True)


#  PUBLIC ENDPOINTS 

@router.get("/", response_model=ProductListResponse)
def get_products(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,  # Search by name or description
    db: Session = Depends(get_db)
):
    """
    GET /products/
    List all products with optional search.
    Public - no authentication required.
    """
    query = db.query(Product)
    
    # Search functionality
    if search:
        search_filter = or_(
            Product.name.ilike(f"%{search}%"),        # Case-insensitive
            Product.description.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    total = query.count()
    products = query.offset(skip).limit(limit).all()
    
    return {"total": total, "items": products}


@router.get("/{product_id}", response_model=ProductResponse)
def get_one_product(product_id: int, db: Session = Depends(get_db)):
    """
    GET /products/{id}
    Get single product by ID.
    Public - no authentication required.
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return product


#  ADMIN ONLY ENDPOINTS 

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    name: str = Form(...),           # Form field
    price: float = Form(...),       # Form field
    description: Optional[str] = Form(None),  # Optional form field
    image: Optional[UploadFile] = File(None), # Optional image upload
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    POST /products/
    Create product with optional image.
    Form data: name, price, description
    File: image (optional)
    Admin only.
    """
    # Create product without image first
    db_product = Product(
        name=name,
        description=description,
        price=price,
        created_by=current_user.id
    )
    
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    # Handle image upload if provided
    if image:
        image_url = save_product_image(image, db_product.id)
        db_product.image_url = image_url
        db.commit()
        db.refresh(db_product)
    
    return db_product


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    name: Optional[str] = Form(None),
    price: Optional[float] = Form(None),
    description: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    remove_image: bool = Form(False),  # Flag to remove existing image
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    PUT /products/{id}
    Update product. All fields optional.
    Form data: name, price, description, remove_image
    File: image (optional, replaces existing)
    Admin only.
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(404, "Product not found")
    
    # Update text fields if provided
    if name is not None:
        product.name = name
    if price is not None:
        product.price = price
    if description is not None:
        product.description = description
    
    # Handle image removal
    if remove_image and product.image_url:
        delete_image_file(product.image_url)
        product.image_url = None
    
    # Handle new image upload
    if image:
        # Delete old image if exists
        if product.image_url:
            delete_image_file(product.image_url)
        
        # Save new image
        product.image_url = save_product_image(image, product.id)
    
    product.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(product)
    
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    DELETE /products/{id}
    Delete product and its image.
    Admin only.
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    
    if not product:
        raise HTTPException(404, "Product not found")
    
    # Delete image file if exists
    if product.image_url:
        delete_image_file(product.image_url)
    
    db.delete(product)
    db.commit()
    
    return None  # 204 No Content


#  HELPER FUNCTIONS 

def save_product_image(file: UploadFile, product_id: int) -> str:
    """
    Save uploaded image and return URL path.
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/webp", "image/jpg"]
    if file.content_type not in allowed_types:
        raise HTTPException(400, f"Invalid type. Allowed: jpeg, png, webp")
    
    # Generate unique filename with product_id prefix
    ext = file.filename.split(".")[-1].lower()
    unique_name = f"product_{product_id}_{uuid.uuid4().hex[:8]}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Return URL path (not filesystem path)
    return f"/uploads/products/{unique_name}"


def delete_image_file(image_url: str):
    """
    Delete image file from filesystem.
    """
    # Convert URL path to filesystem path
    # URL: /uploads/products/product_1_abc123.jpg
    # Path: uploads/products/product_1_abc123.jpg
    file_path = image_url.lstrip("/")
    
    if os.path.exists(file_path):
        os.remove(file_path)
        print(f"Deleted: {file_path}")