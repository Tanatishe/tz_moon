
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.security import verify_api_key
from app.db.session import get_db
from app.models import Building, Organization
from app.models.organization import organization_activities
from app.schemas.organization import OrganizationList, OrganizationResponse

router = APIRouter(prefix="/organizations", tags=["organizations"])

_org_load = [selectinload(Organization.building), selectinload(Organization.phones), selectinload(Organization.activities)]


@router.get(
    "/building/{building_id}",
    response_model=list[OrganizationList],
    summary="Организации в здании",
    description="Список всех организаций, находящихся в указанном здании.",
)
async def list_by_building(
    building_id: int,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    r = await db.execute(
        select(Organization).where(Organization.building_id == building_id)
    )
    return r.scalars().all()


@router.get(
    "/activity/{activity_id}",
    response_model=list[OrganizationList],
    summary="Организации по виду деятельности",
    description="Список организаций с точным совпадением по виду деятельности (без учёта дочерних в дереве).",
)
async def list_by_activity(
    activity_id: int,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    r = await db.execute(
        select(Organization)
        .join(organization_activities)
        .where(organization_activities.c.activity_id == activity_id)
    )
    return r.unique().scalars().all()


@router.get(
    "/search/activity",
    response_model=list[OrganizationResponse],
    summary="Поиск по виду деятельности (дерево)",
    description="Организации по виду деятельности с учётом дерева: результат включает организации с указанным видом и всеми дочерними (например, «Еда» → Еда, Мясная продукция, Молочная продукция).",
)
async def search_by_activity_tree(
    activity_id: int = Query(..., description="ID вида деятельности (включая дочерние)"),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    result = await db.execute(
        text("""
            WITH RECURSIVE descendants AS (
                SELECT id FROM activities WHERE id = :aid
                UNION
                SELECT a.id FROM activities a
                INNER JOIN descendants d ON a.parent_id = d.id
            )
            SELECT DISTINCT o.id FROM organizations o
            INNER JOIN organization_activities oa ON oa.organization_id = o.id
            WHERE oa.activity_id IN (SELECT id FROM descendants)
        """),
        {"aid": activity_id},
    )
    ids = [row[0] for row in result.fetchall()]
    if not ids:
        return []
    r = await db.execute(
        select(Organization).where(Organization.id.in_(ids)).options(*_org_load)
    )
    return [OrganizationResponse.model_validate(x) for x in r.unique().scalars().all()]


@router.get(
    "/search/name",
    response_model=list[OrganizationList],
    summary="Поиск по названию",
    description="Поиск организаций по названию (подстрока, без учёта регистра).",
)
async def search_by_name(
    q: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    pattern = f"%{q}%"
    r = await db.execute(select(Organization).where(Organization.name.ilike(pattern)))
    return r.scalars().all()


@router.get(
    "/nearby",
    response_model=list[OrganizationList],
    summary="Организации в радиусе или прямоугольнике",
    description="Организации, чьи здания попадают в заданный радиус (latitude, longitude, radius_km) или в прямоугольную область (min_lat, max_lat, min_lon, max_lon).",
)
async def list_nearby_radius(
    latitude: float = Query(...),
    longitude: float = Query(...),
    radius_km: float | None = Query(None, description="Радиус в км (приоритет над прямоугольником)"),
    min_lat: float | None = Query(None, description="Мин. широта (прямоугольник)"),
    max_lat: float | None = Query(None, description="Макс. широта"),
    min_lon: float | None = Query(None, description="Мин. долгота"),
    max_lon: float | None = Query(None, description="Макс. долгота"),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    if radius_km is not None and radius_km > 0:
        deg = radius_km / 111.0
        min_lat, max_lat = latitude - deg, latitude + deg
        min_lon, max_lon = longitude - deg, longitude + deg
    elif all(x is not None for x in (min_lat, max_lat, min_lon, max_lon)):
        pass
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Укажите radius_km либо (min_lat, max_lat, min_lon, max_lon)",
        )
    r = await db.execute(
        select(Organization)
        .join(Building)
        .where(
            and_(
                Building.latitude >= min_lat,
                Building.latitude <= max_lat,
                Building.longitude >= min_lon,
                Building.longitude <= max_lon,
            )
        )
    )
    return r.unique().scalars().all()


@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse,
    summary="Организация по ID",
    description="Полная информация об организации по идентификатору.",
)
async def get_organization(
    organization_id: int,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    r = await db.execute(
        select(Organization).where(Organization.id == organization_id).options(*_org_load)
    )
    org = r.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Организация не найдена")
    return OrganizationResponse.model_validate(org)
