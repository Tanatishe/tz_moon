from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_api_key
from app.db.session import get_db
from app.models import Activity
from app.schemas.activity import ActivityResponse

router = APIRouter(prefix="/activities", tags=["activities"])


@router.get(
    "",
    response_model=list[ActivityResponse],
    summary="Список видов деятельности",
    description="Список всех видов деятельности (дерево до 3 уровней).",
)
async def list_activities(
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    r = await db.execute(select(Activity).order_by(Activity.level, Activity.name))
    return [ActivityResponse.model_validate(a) for a in r.scalars().all()]
