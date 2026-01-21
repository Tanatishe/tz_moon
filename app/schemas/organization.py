from typing import Any

from pydantic import BaseModel, field_validator

from app.schemas.activity import ActivityResponse
from app.schemas.building import BuildingResponse


class OrganizationPhoneBase(BaseModel):
    phone: str


class OrganizationBase(BaseModel):
    name: str
    building_id: int


class OrganizationList(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class OrganizationResponse(OrganizationBase):
    id: int
    phones: list[str] = []
    building: BuildingResponse | None = None
    activities: list[ActivityResponse] = []

    class Config:
        from_attributes = True

    @field_validator("phones", mode="before")
    @classmethod
    def phones_to_list(cls, v: Any) -> list[str]:
        if not v:
            return []
        if hasattr(v, "__iter__") and v and hasattr(next(iter(v), None), "phone"):
            return [x.phone for x in v]
        return list(v) if isinstance(v, (list, tuple)) else [v]
