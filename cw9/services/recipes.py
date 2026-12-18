from flask import current_app

from database import get_db
from database.recipes import RecipeRepository

from .errors import NotFoundError, PermissionDeniedError, ValidationError


CATEGORIES = ("Все", "Завтрак", "Обед", "Ужин", "Перекус", "Десерт", "Напиток")
SORTS = ("Новые", "Старые", "Быстрые", "Долгие")
UNITS = ("г", "кг", "мл", "л", "шт")


def _validate_category(category):
    return isinstance(category, str) and category in CATEGORIES


def _validate_sort(sort):
    return isinstance(sort, str) and sort in SORTS


def _get_recipe(repository, recipe_id):
    recipe = repository.get(recipe_id)
    if recipe is None:
        raise NotFoundError("Рецепт не найден.")
    return recipe


def _can_manage(recipe, user):
    return user is not None and (user["id"] == recipe["user_id"])


def validate_recipe_name(name):
    return isinstance(name, str) and 10 <= len(name) <= 80 and \
        not name.isspace()


def validate_cook_time(cook_time):
    try:
        return int(cook_time) > 0
    except ValueError:
        return False


def validate_ingredient_name(name):
    return isinstance(name, str) and 3 <= len(name) <= 60 and \
        not name.isspace()


def validate_amount(amount):
    try:
        return float(amount) > 0
    except ValueError:
        return False


def validate_unit(unit):
    return isinstance(unit, str) and unit in UNITS


def validate_ingredient(name, amount, unit):
    if not validate_ingredient_name(name):
        raise ValidationError("Название ингредиента состоит из 3-60 символов.")
    if not validate_amount(amount):
        raise ValidationError("Кол-во ингредиента является положительным числом.")
    if not validate_unit(unit):
        raise ValidationError("Недопустимая единица измерения ингредиента.")


def validate_desc(desc):
    return isinstance(desc, str) and 30 <= len(desc) <= 300 and \
        not desc.isspace()


def validate_image_url(image_url):
    return isinstance(image_url, str)


def validate_step(desc, image_url):
    if not validate_desc(desc):
        raise ValidationError(
            "Описание шага приготовления состоит из 120-300 символов."
        )
    if not validate_image_url(image_url):
        raise ValidationError("URL изображения шага приготовления является строкой.")


def _validate_recipe(
    recipe_name,
    category,
    cook_time,
    ingredients,
    steps,
):
    if not validate_recipe_name(recipe_name):
        raise ValidationError("Название рецепта состоит из 10-80 символов.")
    if not _validate_category(category):
        raise ValidationError("Недопустимая категория.")
    if not validate_cook_time(cook_time):
        raise ValidationError("Время приготовления является натуральным числом.")
    for ingredient_name, amount, unit in ingredients:
        validate_ingredient(ingredient_name, amount, unit)
    for desc, image_url in steps:
        validate_step(desc, image_url)


def _require_permission(recipe, user):
    if not _can_manage(recipe, user):
        raise PermissionDeniedError()


class RecipeListService:
    def __init__(self, search_query="", category="Все", sort="Новые"):
        self._search_query = search_query
        self._category = category
        self._sort = sort

    def _normalize_search_query(self, value):
        value = value.strip()
        if len(value) > 128:
            raise ValidationError("Поисковой запрос должен содержать не более 128 символов.")
        return value.casefold()

    def execute(self):
        search_query = self._normalize_search_query(self._search_query)
        if not _validate_category(self._category):
            raise ValidationError("Недопустимая категория.")
        if not _validate_sort(self._sort):
            raise ValidationError("Недопустимый тип сортировки.")
        return RecipeRepository(get_db()).list(
            search_query,
            self._category,
            self._sort,
        )


class GetRecipeDetailService:
    def __init__(self, recipe_id, user):
        self._recipe_id = recipe_id
        self._user = user

    def execute(self):
        repository = RecipeRepository(get_db())
        recipe = _get_recipe(repository, self._recipe_id)
        ingredients = repository.ingredient_list(self._recipe_id)
        steps = repository.step_list(self._recipe_id)
        return recipe, ingredients, steps, _can_manage(recipe, self._user)


class AddRecipeService:
    def __init__(
        self,
        user_id,
        name,
        category,
        cook_time,
        ingredients,
        steps,
    ):
        self._user_id = user_id
        self._name = name
        self._category = category
        self._cook_time = cook_time
        self._ingredients = ingredients
        self._steps = steps

    def execute(self):
        _validate_recipe(
            self._name,
            self._category,
            self._cook_time,
            self._ingredients,
            self._steps,
        )
        with get_db() as db:
            repository = RecipeRepository(db)
            recipe_id = repository.add_recipe(
                self._user_id,
                self._name,
                self._category,
                self._cook_time,
                self._ingredients,
                self._steps,
            )
        current_app.logger.info(
            "Рецепт recipe_id=%d user_id=%d добавлен.",
            recipe_id,
            self._user_id,
        )
        return recipe_id


class GetManagedRecipeService:
    def __init__(self, recipe_id, user):
        self._recipe_id = recipe_id
        self._user = user

    def execute(self):
        repository = RecipeRepository(get_db())
        recipe = _get_recipe(repository, self._recipe_id)
        ingredients = repository.ingredient_list(self._recipe_id)
        steps = repository.step_list(self._recipe_id)
        _require_permission(recipe, self._user)
        return recipe, ingredients, steps


class EditRecipeService:
    def __init__(
        self,
        recipe,
        user,
        name,
        category,
        cook_time,
        ingredients,
        steps,
    ):
        self._recipe = recipe
        self._user = user
        self._name = name
        self._category = category
        self._cook_time = cook_time
        self._ingredients = ingredients
        self._steps = steps

    def execute(self):
        _require_permission(self._recipe, self._user)
        _validate_recipe(
            self._name,
            self._category,
            self._cook_time,
            self._ingredients,
            self._steps,
        )
        with get_db() as db:
            RecipeRepository(db).edit(
                self._recipe["recipe_id"],
                self._name,
                self._category,
                self._cook_time,
                self._ingredients,
                self._steps,
            )


class DeleteRecipeService:
    def __init__(self, recipe, user):
        self._recipe = recipe
        self._user = user

    def execute(self):
        _require_permission(self._recipe, self._user)
        recipe_id = self._recipe["recipe_id"]
        with get_db() as db:
            RecipeRepository(db).delete(recipe_id)
        current_app.logger.info(
            "Рецепт recipe_id=%d user_id=%d удален.",
            recipe_id,
            self._user["id"],
        )