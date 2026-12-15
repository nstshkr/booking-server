from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import auth, models, schemas
from ..database import get_db

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.post("", response_model=schemas.BookingOut, status_code=201)
def create_booking(
    payload: schemas.BookingCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    room = (
        db.query(models.Room)
        .filter(models.Room.id == payload.room_id, models.Room.is_active == True)  # noqa: E712
        .first()
    )
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    if payload.start_time < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Cannot book in the past")

    conflict = (
        db.query(models.Booking)
        .filter(
            models.Booking.room_id == payload.room_id,
            models.Booking.status == "active",
            models.Booking.start_time < payload.end_time,
            models.Booking.end_time > payload.start_time,
        )
        .first()
    )
    if conflict:
        raise HTTPException(status_code=409, detail="Time slot already booked")

    booking = models.Booking(
        user_id=user.id,
        room_id=payload.room_id,
        start_time=payload.start_time,
        end_time=payload.end_time,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/my", response_model=List[schemas.BookingOut])
def my_bookings(
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    return db.query(models.Booking).filter(models.Booking.user_id == user.id).all()


@router.patch("/{booking_id}/cancel", response_model=schemas.BookingOut)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(auth.get_current_user),
):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != user.id and not user.is_admin:
        raise HTTPException(status_code=403, detail="Not your booking")
    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    return booking