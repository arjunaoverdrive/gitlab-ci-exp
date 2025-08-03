from typing import List

from pydantic import BaseModel, Field


class BaseIngredient(BaseModel):
    name: str = Field(description="Название", min_length=2)
    amount: int = Field(description="Количество в граммах", ge=1)

    class Config:
        orm_mode = True


class BaseRecipe(BaseModel):
    name: str = Field(description="Название", min_length=2)
    cooking_time: int = Field(description="Время готовки в минутах", ge=1)

    class Config:
        orm_mode = True


class SimpleRecipe(BaseRecipe):
    id: int = Field(description="Идентификатор")
    views: int = Field(description="Количество просмотров")

    class Config:
        orm_mode = True


class CreateRecipe(BaseRecipe):
    ingredients: List["BaseIngredient"] = Field(
        description="Список ингредиентов", min_items=1
    )
    description: str = Field(description="Описание рецепта", min_length=10)

    class Config:
        orm_mode = True


class FullRecipe(BaseRecipe):
    id: int
    ingredients: List["BaseIngredient"] = (
        Field(description="Список ингредиентов"))
    description: str = Field(description="Описание рецепта")

    class Config:
        orm_mode = True
