
from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_api_key
from app.db.session import get_db
from app.models import Building
from app.schemas.building import BuildingResponse

router = APIRouter(prefix="/buildings", tags=["buildings"])


@router.get(
    "",
    response_model=list[BuildingResponse],
    summary="Список зданий",
    description="Список зданий. Опционально: фильтр по радиусу (latitude, longitude, radius_km) или по прямоугольнику (min_lat, max_lat, min_lon, max_lon).",
)
async def list_buildings(
    latitude: float | None = Query(None),
    longitude: float | None = Query(None),
    radius_km: float | None = Query(None),
    min_lat: float | None = Query(None),
    max_lat: float | None = Query(None),
    min_lon: float | None = Query(None),
    max_lon: float | None = Query(None),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    q = select(Building)
    if radius_km is not None and radius_km > 0 and latitude is not None and longitude is not None:
        deg = radius_km / 111.0
        min_lat, max_lat = latitude - deg, latitude + deg
        min_lon, max_lon = longitude - deg, longitude + deg
    if all(x is not None for x in (min_lat, max_lat, min_lon, max_lon)):
        q = q.where(
            and_(
                Building.latitude >= min_lat,
                Building.latitude <= max_lat,
                Building.longitude >= min_lon,
                Building.longitude <= max_lon,
            )
        )
    r = await db.execute(q)
    return [BuildingResponse.model_validate(b) for b in r.scalars().all()]
