from typing import List, Sequence, Any

from fastapi import FastAPI, Path, Depends
from sqlalchemy import Row, RowMapping
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

import models
import schemas
from database import engine, get_db
from exceptions import NotFoundException
from models import Recipe

app = FastAPI()


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)


@app.on_event("shutdown")
async def shutdown():
    await engine.dispose()


@app.post('/recipes', response_model=schemas.FullRecipe, status_code=201)
async def recipes(recipe: schemas.CreateRecipe, session: AsyncSession = Depends(get_db)) -> Recipe:
    recipe_dict = recipe.dict()
    ingredients_dicts = []
    for key in list(recipe_dict):
        if isinstance(recipe_dict[key], list):
            ingredients_dicts = recipe_dict[key]
            del recipe_dict[key]
    new_recipe = Recipe(**recipe_dict)
    for ingredient_dict in ingredients_dicts:
        new_recipe.ingredients.append(models.Ingredient(**ingredient_dict))
    async with session.begin():
        session.add(new_recipe)
        await session.commit()
    return new_recipe


@app.get('/recipes', response_model=List[schemas.SimpleRecipe])
async def recipes(session: AsyncSession = Depends(get_db)) -> Sequence[Recipe]:
    res = await session.execute(select(Recipe))
    return res.scalars().all()


@app.get("/recipes/{recipe_id}", response_model=schemas.FullRecipe)
async def recipe(
        recipe_id: int = Path(
            ...,
            title='Id of the recipe'),
        session: AsyncSession = Depends(get_db)) -> Row[Any] | RowMapping:
    res = await session.execute(select(Recipe).where(Recipe.id == recipe_id))

    res_recipe = res.scalars().one_or_none()
    if not res_recipe:
        raise NotFoundException(detail=f'Recipe with id {recipe_id} not found')

    res_recipe.views += 1
    await session.commit()

    return res_recipe
