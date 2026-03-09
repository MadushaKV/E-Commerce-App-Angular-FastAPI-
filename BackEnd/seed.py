from app.database import SessionLocal
from app.models import User, Product, Category, UserRole 
from app.auth import get_password_hash

db = SessionLocal()

# Create admin (keep your existing code)
admin = User(
    username="admin",
    hashed_password=get_password_hash("admin123"),
    role=UserRole.ADMIN
)
db.add(admin)
db.commit()
db.refresh(admin)
print(f"Admin: admin/admin123 (ID: {admin.id})")

# Create sample products (keep your existing code)
products = [
    Product(name="iPhone 15", description="Latest Apple smartphone", price=999.99, image_url=None, created_by=admin.id),
    Product(name="MacBook Pro", description="Professional laptop", price=1999.99, image_url=None, created_by=admin.id),
    Product(name="AirPods Pro", description="Noise cancelling earbuds", price=249.99, image_url=None, created_by=admin.id),
]

for p in products:
    db.add(p)

db.commit()
print(f"Created {len(products)} products")

# ADD THIS NEW SECTION - Sample categories
categories = [
    Category(name="Electronics", description="Gadgets and devices", image_url=None),
    Category(name="Clothing", description="Fashion and apparel", image_url=None),
    Category(name="Books", description="Physical and digital books", image_url=None),
]

for c in categories:
    db.add(c)

db.commit()
print(f"Created {len(categories)} categories")

db.close()