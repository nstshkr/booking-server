from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import auth, bookings, rooms

Base.metadata.create_all(bind=engine)

from . import models
from .auth import hash_password
from .database import SessionLocal

db = SessionLocal()
if not db.query(models.User).filter(models.User.email == "admin@example.com").first():
    db.add(models.User(
        email="admin@example.com",
        hashed_password=hash_password("admin123"),
        is_admin=True,
    ))
    db.commit()
db.close()

app = FastAPI(title="Rehearsal Room Booking API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(rooms.router)
app.include_router(bookings.router)


@app.get("/health")
def health():
    return {"status": "ok"}