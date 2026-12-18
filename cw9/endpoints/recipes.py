from flask import Blueprint

from services.recipe_views import (
    AddRecipeViewService, EditRecipeViewService, RecipeDetailViewService,
    RecipeListViewService, RemoveRecipeViewService
)
from .auth import check_csrf, get_user, login_required


recipes = Blueprint("recipes", __name__)


@recipes.get("/")
def index():
    service = RecipeListViewService()
    return service.execute()


@recipes.get("/recipe/<int:recipe_id>")
def detail(recipe_id):
    service = RecipeDetailViewService(recipe_id, get_user())
    return service.execute()


@recipes.route("/recipe/add", methods=["GET", "POST"])
@login_required
def add():
    service = AddRecipeViewService(get_user(), check_csrf)
    return service.execute()


@recipes.route("/recipe/edit/<int:recipe_id>", methods=["GET", "POST"])
@login_required
def edit(recipe_id):
    service = EditRecipeViewService(recipe_id, get_user(), check_csrf)
    return service.execute()


@recipes.post("/recipe/remove/<int:recipe_id>")
@login_required
def remove(recipe_id):
    service = RemoveRecipeViewService(recipe_id, get_user(), check_csrf)
    return service.execute()