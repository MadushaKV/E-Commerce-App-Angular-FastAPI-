from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth, products, user, admin, products_full
from fastapi.staticfiles import StaticFiles
from app.routers import categories
from app.routers import profile

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI JWT Auth with RBAC")

# CORS for Angular frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(auth.router)
app.include_router(products_full.router)
app.include_router(user.router)
app.include_router(admin.router)
app.include_router(categories.router)
app.include_router(profile.router)

@app.get("/")
def root():
    return {
        "message": "RBAC API",
        "endpoints": {
            "public": ["/products", "/auth/register", "/auth/login"],
            "user": ["/user/dashboard", "/user/orders", "/user/wishlist", "/user/profile", "/user/support"],
            "admin": ["/admin/dashboard", "/admin/users", "/admin/analytics", "/admin/logs", "/admin/settings"]
        }
    }