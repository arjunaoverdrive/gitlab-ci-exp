from typing import List, Optional, Sequence

from fastapi import Depends, FastAPI, Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

import app.models as m
import app.schemas as s
from app.database import engine, get_db
from app.exceptions import NotFoundException
from app.models import Recipe

app = FastAPI()


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(m.Base.metadata.create_all)


@app.on_event("shutdown")
async def shutdown():
    await engine.dispose()


@app.post("/recipes", response_model=s.FullRecipe, status_code=201)
async def recipes(
        recipe: s.CreateRecipe, session: AsyncSession = Depends(get_db)  # noqa: B008, E501
) -> m.Recipe:
    recipe_dict = recipe.dict()
    ingredients_dicts = []
    for key in list(recipe_dict):
        if isinstance(recipe_dict[key], list):
            ingredients_dicts = recipe_dict[key]
            del recipe_dict[key]
    new_recipe = Recipe(**recipe_dict)
    for ingredient_dict in ingredients_dicts:
        new_recipe.ingredients.append(m.Ingredient(**ingredient_dict))
    async with session.begin():
        session.add(new_recipe)
        await session.commit()
    return new_recipe


@app.get("/recipes", response_model=List[s.SimpleRecipe])
async def list_recipes(session: AsyncSession = Depends(get_db)) -> (  # noqa: B008, E501
        Sequence)[Recipe]:
    res = await session.execute(select(Recipe))
    return res.scalars().all()


@app.get("/recipes/{recipe_id}", response_model=s.FullRecipe)
async def recipe(
        recipe_id: int = Path(..., title="Id of the recipe"),  # noqa: B008
        session: AsyncSession = Depends(get_db),  # noqa: B008
) -> s.FullRecipe:
    res = await session.execute(select(Recipe).filter_by(id=recipe_id))

    res_recipe: Optional[Recipe] = res.scalars().one_or_none()
    if not res_recipe:
        raise NotFoundException(detail=f"Recipe with id {recipe_id} not found")

    res_recipe.views += 1
    await session.commit()

    return s.FullRecipe.from_orm(res_recipe)
