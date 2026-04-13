from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .routers import auth, public_artworks, admin_artworks
from .services.s3_service import s3_service
from .core.database import AsyncSessionLocal, engine, Base
from .models.user import User
from .core.security import get_password_hash
from sqlalchemy.future import select

app = FastAPI(title=settings.PROJECT_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(public_artworks.router)
app.include_router(admin_artworks.router)

@app.on_event("startup")
async def startup_event():
    # Ensure MinIO bucket exists
    await s3_service.ensure_bucket_exists()
    
    # Optional: Initial admin user creation if it doesn't exist
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.username == settings.ADMIN_USERNAME))
        if not result.scalar_one_or_none():
            admin_user = User(
                username=settings.ADMIN_USERNAME,
                hashed_password=get_password_hash(settings.ADMIN_PASSWORD)
            )
            session.add(admin_user)
            await session.commit()

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME}"}
