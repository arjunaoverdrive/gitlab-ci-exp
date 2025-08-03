import pytest
from app.database import Base, get_db
from app.main import app
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlalchemy.orm.session import sessionmaker

DATABASE_URL_TEST = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(DATABASE_URL_TEST, echo=True)
test_async_session = sessionmaker(
    bind=test_engine, expire_on_commit=False, class_=AsyncSession
)


async def override_get_db():
    async with test_async_session() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="class", autouse=True)
async def prepare_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def async_client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio(loop_scope="class")
class Tests:
    recipe = {
        "name": "scrambled_eggs",
        "cooking_time": 15,
        "description": "best eggs recipe ever",
        "ingredients": [
            {"name": "eggs", "amount": 4},
            {"name": "bacon", "amount": 100},
            {"name": "salt", "amount": 1},
            {"name": "spices", "amount": 1},
        ],
    }

    recipe_with_id = {
        "cooking_time": 15,
        "description": "best eggs recipe ever",
        "id": 1,
        "ingredients": [
            {"amount": 4, "name": "eggs"},
            {"amount": 100, "name": "bacon"},
            {"amount": 1, "name": "salt"},
            {"amount": 1, "name": "spices"},
        ],
        "name": "scrambled_eggs",
    }

    async def test_get_recipes(self, async_client):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/recipes")
        assert response.status_code == 200
        assert response.json() == []

    async def test_post_recipe(self, async_client):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/recipes", json=self.recipe)
        assert response.status_code == 201
        assert response.json() == self.recipe_with_id

    async def test_post_recipe_get_422(
        self,
    ):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/recipes", json={})
        assert response.status_code == 422

    async def test_get_recipe_by_id(self):
        self.recipe["id"] = 1
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/recipes/1")
        assert response.status_code == 200
        assert response.json() == self.recipe

    async def test_get_recipy_by_id_get_404(self):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("recipes/2")
        assert response.status_code == 404
        assert response.json() == {"detail": "Recipe with id 2 not found"}
