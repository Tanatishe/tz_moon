import asyncio
import os

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.session import Base
from app.models import Activity, Building, Organization, OrganizationPhone
from app.models.organization import organization_activities


async def seed():
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/organizations_db",
    )
    engine = create_async_engine(database_url, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        r = await session.execute(text("SELECT 1 FROM buildings LIMIT 1"))
        if r.scalar():
            return

        food = Activity(name="Еда", parent_id=None, level=0)
        session.add(food)
        await session.flush()

        meat = Activity(name="Мясная продукция", parent_id=food.id, level=1)
        dairy = Activity(name="Молочная продукция", parent_id=food.id, level=1)
        session.add_all([meat, dairy])
        await session.flush()

        cars = Activity(name="Автомобили", parent_id=None, level=0)
        session.add(cars)
        await session.flush()

        trucks = Activity(name="Грузовые", parent_id=cars.id, level=1)
        passenger = Activity(name="Легковые", parent_id=cars.id, level=1)
        session.add_all([trucks, passenger])
        await session.flush()

        parts = Activity(name="Запчасти", parent_id=passenger.id, level=2)
        accessories = Activity(name="Аксессуары", parent_id=passenger.id, level=2)
        session.add_all([parts, accessories])
        await session.flush()

        b1 = Building(address="г. Москва, ул. Блюхера, 32/1", latitude=55.7558, longitude=37.6173)
        b2 = Building(address="г. Москва, ул. Ленина 1, офис 3", latitude=55.7512, longitude=37.6189)
        b3 = Building(address="г. Москва, ул. Тверская, 10", latitude=55.7601, longitude=37.6048)
        session.add_all([b1, b2, b3])
        await session.flush()

        o1 = Organization(name='ООО "Рога и Копыта"', building_id=b1.id)
        session.add(o1)
        await session.flush()
        session.add_all([
            OrganizationPhone(organization_id=o1.id, phone="2-222-222"),
            OrganizationPhone(organization_id=o1.id, phone="3-333-333"),
            OrganizationPhone(organization_id=o1.id, phone="8-923-666-13-13"),
        ])
        await session.execute(
            organization_activities.insert(),
            [{"organization_id": o1.id, "activity_id": meat.id}, {"organization_id": o1.id, "activity_id": dairy.id}],
        )

        o2 = Organization(name='ООО "МясКомбинат"', building_id=b1.id)
        session.add(o2)
        await session.flush()
        session.add(OrganizationPhone(organization_id=o2.id, phone="8-800-555-00-01"))
        await session.execute(organization_activities.insert(), [{"organization_id": o2.id, "activity_id": meat.id}])

        o3 = Organization(name='ИП "Молочный двор"', building_id=b2.id)
        session.add(o3)
        await session.flush()
        session.add_all([
            OrganizationPhone(organization_id=o3.id, phone="8-495-111-22-33"),
            OrganizationPhone(organization_id=o3.id, phone="8-495-111-22-34"),
        ])
        await session.execute(organization_activities.insert(), [{"organization_id": o3.id, "activity_id": dairy.id}])

        o4 = Organization(name='ООО "АвтоЗапчасти"', building_id=b3.id)
        session.add(o4)
        await session.flush()
        session.add(OrganizationPhone(organization_id=o4.id, phone="8-926-777-88-99"))
        await session.execute(organization_activities.insert(), [{"organization_id": o4.id, "activity_id": parts.id}])

        o5 = Organization(name='ООО "АвтоАксессуары"', building_id=b3.id)
        session.add(o5)
        await session.flush()
        session.add(OrganizationPhone(organization_id=o5.id, phone="8-916-333-44-55"))
        await session.execute(organization_activities.insert(), [{"organization_id": o5.id, "activity_id": accessories.id}])

        o6 = Organization(name='ООО "Еда и точка"', building_id=b2.id)
        session.add(o6)
        await session.flush()
        session.add(OrganizationPhone(organization_id=o6.id, phone="8-800-100-20-30"))
        await session.execute(
            organization_activities.insert(),
            [{"organization_id": o6.id, "activity_id": food.id}, {"organization_id": o6.id, "activity_id": meat.id}],
        )

        await session.commit()

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
