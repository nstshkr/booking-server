from datetime import datetime, timezone

from pydantic import BaseModel, EmailStr, field_validator, model_validator


class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    is_admin: bool

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RoomCreate(BaseModel):
    name: str
    capacity: int = 1
    description: str = ""


class RoomOut(BaseModel):
    id: int
    name: str
    capacity: int
    description: str
    is_active: bool

    class Config:
        from_attributes = True


class BookingCreate(BaseModel):
    room_id: int
    start_time: datetime
    end_time: datetime

    @field_validator("start_time", "end_time")
    @classmethod
    def normalize_datetime(cls, v: datetime) -> datetime:
        # Приводим дату с 'Z' или другим поясом к UTC без tzinfo
        if v.tzinfo is not None:
            v = v.astimezone(timezone.utc).replace(tzinfo=None)
        return v

    @model_validator(mode="after")
    def end_after_start(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class BookingOut(BaseModel):
    id: int
    room_id: int
    user_id: int
    start_time: datetime
    end_time: datetime
    status: str

    class Config:
        from_attributes = True