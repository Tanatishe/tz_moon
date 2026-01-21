
from pydantic import BaseModel


class ActivityBase(BaseModel):
    name: str
    parent_id: int | None = None
    level: int = 0


class ActivityCreate(ActivityBase):
    pass


class ActivityResponse(ActivityBase):
    id: int

    class Config:
        from_attributes = True


class ActivityTreeResponse(ActivityResponse):
    children: list["ActivityTreeResponse"] = []


ActivityTreeResponse.model_rebuild()
