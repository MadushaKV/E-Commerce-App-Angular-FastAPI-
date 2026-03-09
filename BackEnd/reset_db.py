from app.database import engine, Base
from app.models import User, Product, Category

print("Dropping tables...")
Base.metadata.drop_all(bind=engine)

print("Creating tables...")
Base.metadata.create_all(bind=engine)

print("Done! Tables: users, products, categories")