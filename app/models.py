from typing import List

from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, relationship
from sqlalchemy.testing.schema import mapped_column

from app.database import Base

integration_table = Table(
    "ingredients_in_recipe",
    Base.metadata,
    Column("recipe_id", ForeignKey("recipes.id"), primary_key=True),
    Column("ingredient_id", ForeignKey("ingredients.id"), primary_key=True),
)


class Recipe(Base):
    __tablename__ = "recipes"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, index=True)
    cooking_time: Mapped[int] = mapped_column(Integer, index=True)
    description: Mapped[str] = mapped_column(String)
    views: Mapped[int] = mapped_column(Integer, server_default="0")

    ingredients: Mapped[List["Ingredient"]] = relationship(
        "Ingredient",
        secondary=integration_table,
        back_populates="recipes",
        lazy="selectin",
    )


class Ingredient(Base):
    __tablename__ = "ingredients"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, index=True)
    amount: Mapped[int] = mapped_column(Integer)

    recipes: Mapped[List[Recipe]] = relationship(
        "Recipe", secondary=integration_table, back_populates="ingredients"
    )
