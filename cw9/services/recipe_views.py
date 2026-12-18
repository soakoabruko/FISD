from flask import flash, redirect, render_template, request, url_for

from .errors import ValidationError
from .recipes import (
    AddRecipeService, DeleteRecipeService, EditRecipeService,
    GetManagedRecipeService, GetRecipeDetailService, RecipeListService
)


class RecipeListViewService:
    def execute(self):
        search_query = request.args.get("search_query", "")
        category = request.args.get("category", "Все")
        sort = request.args.get("sort", "Новые")
        recipes = RecipeListService(search_query, category, sort).execute()
        return render_template(
            "index.html",
            recipes=recipes,
            search_query=search_query,
            category=category,
            sort=sort,
        )


class RecipeDetailViewService:
    def __init__(self, recipe_id, user):
        self._recipe_id = recipe_id
        self._user = user

    def execute(self):
        recipe, ingredients, steps, can_manage = GetRecipeDetailService(
            self._recipe_id,
            self._user,
        ).execute()
        return render_template(
            "recipe_detail.html",
            recipe=recipe,
            ingredients=ingredients,
            steps=steps,
            can_manage=can_manage,
        )


class AddRecipeViewService:
    def __init__(self, user, check_csrf):
        self._user = user
        self._check_csrf = check_csrf

    def execute(self):
        if request.method == "GET":
            return render_template("add_recipe.html")

        self._check_csrf()
        recipe_name = request.form.get("recipe_name", "")
        category = request.form.get("category", "")
        cook_time = request.form.get("cook_time", "")
        ingredient_names = request.form.getlist("ingredient_name")
        amounts = request.form.getlist("amount")
        units = request.form.getlist("unit")
        ingredients = tuple(zip(ingredient_names, amounts, units))
        descs = request.form.getlist("desc")
        image_urls = request.form.getlist("image_url")
        steps = tuple(zip(descs, image_urls))
        try:
            recipe_id = AddRecipeService(
                self._user["id"],
                recipe_name,
                category,
                cook_time,
                ingredients,
                steps,
            ).execute()
        except ValidationError as error:
            flash(str(error), "error")
            return render_template(
                "add_recipe.html",
                name=recipe_name,
                category=category,
                cook_time=cook_time,
                ingredients=ingredients,
                steps=steps,
            ), 400

        flash("Рецепт добавлен.", "success")
        return redirect(url_for("recipes.detail", recipe_id=recipe_id))


class EditRecipeViewService:
    def __init__(self, recipe_id, user, check_csrf):
        self._recipe_id = recipe_id
        self._user = user
        self._check_csrf = check_csrf

    def execute(self):
        recipe, ingredients, steps = GetManagedRecipeService(
            self._recipe_id,
            self._user,
        ).execute()
        if request.method == "GET":
            return render_template(
                "edit_recipe.html",
                recipe_id=self._recipe_id,
                recipe_name=recipe["name"],
                category=recipe["category"],
                cook_time=recipe["cook_time"],
                ingredients=ingredients,
                steps=steps,
            )

        self._check_csrf()
        recipe_name = request.form.get("recipe_name", "")
        category = request.form.get("category", "")
        cook_time = request.form.get("cook_time", "")
        ingredient_names = request.form.getlist("ingredient_name")
        amounts = request.form.getlist("amount")
        units = request.form.getlist("unit")
        ingredients = tuple(zip(ingredient_names, amounts, units))
        descs = request.form.getlist("desc")
        image_urls = request.form.getlist("image_url")
        steps = tuple(zip(descs, image_urls))
        try:
            EditRecipeService(
                recipe,
                self._user,
                recipe_name,
                category,
                cook_time,
                ingredients,
                steps,
            ).execute()
        except ValidationError as error:
            flash(str(error), "error")
            return render_template(
                "edit_recipe.html",
                recipe_id=self._recipe_id,
                recipe_name=recipe_name,
                category=category,
                cook_time=cook_time,
                ingredients=ingredients,
                steps=steps,
            ), 400
        
        return redirect(url_for("recipes.detail", recipe_id=self._recipe_id))


class RemoveRecipeViewService:
    def __init__(self, recipe_id, user, check_csrf):
        self._recipe_id = recipe_id
        self._user = user
        self._check_csrf = check_csrf

    def execute(self):
        recipe, ingredients, steps = GetManagedRecipeService(
            self._recipe_id,
            self._user,
        ).execute()
        self._check_csrf()
        DeleteRecipeService(recipe, self._user).execute()
        flash("Рецепт удален.", "success")
        return redirect(url_for("recipes.index"))
