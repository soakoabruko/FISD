#!/usr/bin/env python3
from dataclasses import dataclass
from enum import StrEnum


@dataclass(slots=True)
class User:
    id: int
    email: str
    password_hash: str
    username: str


class RecipeCategory(StrEnum):
    BREAKFAST = "Завтрак"
    LUNCH = "Обед"
    DINNER = "Ужин"

    SNACK = "Перекус"
    DESSERT = "Десерт"
    DRINK = "Напиток"


ALL_RECIPE_CATEGORY_OPTION = "Все"


class IngredientUnit(StrEnum):
    GRAM = "г"
    KILOGRAM = "кг"
    MILLILITER = "мл"
    LITER = "л"
    PIECE = "шт."


@dataclass(frozen=True, slots=True)
class Ingredient:
    name: str
    amount: float
    unit: IngredientUnit


@dataclass(frozen=True, slots=True)
class RecipeStep:
    desc: str
    image_url: str


@dataclass(slots=True)
class Recipe:
    id: int
    author: User
    title: str
    category: RecipeCategory
    cook_time: int
    ingredients: list[Ingredient]
    steps: list[RecipeStep]


RECIPE_CATEGORY_OPTIONS = (ALL_RECIPE_CATEGORY_OPTION, *RecipeCategory)
RECIPE_SORT_OPTIONS = ("Новые", "Старые", "Быстрые", "Долгие")