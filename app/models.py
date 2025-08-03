from sqlalchemy import Column, String, Integer, ForeignKey, Table
from sqlalchemy.orm import relationship

from database import Base

integration_table = Table('ingredients_in_recipe', Base.metadata,
                          Column('recipe_id', ForeignKey('recipes.id'), primary_key=True),
                          Column('ingredient_id', ForeignKey('ingredients.id'), primary_key=True)
                          )


class Recipe(Base):
    __tablename__ = 'recipes'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    cooking_time = Column(Integer, index=True)
    description = Column(String)
    views = Column(Integer, server_default='0')

    ingredients = relationship(
        'Ingredient',
        secondary=integration_table,
        back_populates='recipes',
        lazy='selectin'
    )


class Ingredient(Base):
    __tablename__ = 'ingredients'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    amount = Column(Integer)

    recipes = relationship(
        'Recipe',
        secondary=integration_table,
        back_populates='ingredients'
    )
