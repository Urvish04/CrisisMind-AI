from datetime import datetime
from pydantic import BaseModel, Field


class IncidentBase(BaseModel):
    title: str = Field(min_length=3, max_length=500)
    description: str | None = None
    disaster_type: str = Field(min_length=2, max_length=50)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    country: str | None = Field(default=None, max_length=100)
    event_date: datetime
    severity_score: float | None = Field(default=None, ge=0, le=10)
    severity_label: str | None = Field(default=None, max_length=50)
    source_id: int | None = None
    source_url: str | None = None


class IncidentCreate(IncidentBase):
    pass


class IncidentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=500)
    description: str | None = None
    disaster_type: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    country: str | None = None
    event_date: datetime | None = None
    severity_score: float | None = Field(default=None, ge=0, le=10)
    severity_label: str | None = None
    source_id: int | None = None
    source_url: str | None = None


class IncidentOut(IncidentBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True