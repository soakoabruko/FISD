#!/usr/bin/env python3
import sqlite3

from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    request,
    url_for,
)

from database import (
    create_recipe,
    delete_recipe,
    get_all_recipes,
    get_recipe_by_id,
    init_db,
    update_recipe,
)
from model import (
    ALL_RECIPE_CATEGORY_OPTION,
    RECIPE_CATEGORY_OPTIONS,
    RECIPE_SORT_OPTIONS,
    Ingredient,
    IngredientUnit,
    RecipeCategory,
    RecipeStep,
)


app = Flask(__name__)

init_db()


@app.route("/")
def index():
    search_query = request.args.get("search_query", "").strip()
    raw_category = request.args.get(
        "category",
        ALL_RECIPE_CATEGORY_OPTION,
    ).strip()
    raw_sort = request.args.get(
        "sort",
        "Новые",
    ).strip()

    if raw_category not in RECIPE_CATEGORY_OPTIONS:
        abort(400)

    if raw_sort not in RECIPE_SORT_OPTIONS:
        abort(400)

    try:
        filtered_recipes = get_all_recipes(
            search_query=search_query,
            category=raw_category,
            sort=raw_sort,
        )
    except sqlite3.Error:
        abort(500)

    return render_template(
        "index.html",
        category_lst=RECIPE_CATEGORY_OPTIONS,
        sort_lst=RECIPE_SORT_OPTIONS,
        search_query=search_query,
        category=raw_category,
        sort=raw_sort,
        recipes=filtered_recipes,
    )


@app.route("/recipe/<int:recipe_id>")
def recipe_detail(recipe_id):
    try:
        recipe = get_recipe_by_id(recipe_id)
    except sqlite3.Error:
        abort(500)

    if recipe is None:
        abort(404)

    return render_template("recipe_detail.html", recipe=recipe)


def parse_recipe_form(recipe_form):
    raw_title = recipe_form.get("title", "").strip()
    raw_category = recipe_form.get("category", "").strip()
    raw_cook_time = recipe_form.get("cook_time", "").strip()
    raw_ingredients = [
        {
            "name": name,
            "amount": amount,
            "unit": unit,
        }
        for name, amount, unit in zip(
            recipe_form.getlist("ingredient_name[]"),
            recipe_form.getlist("ingredient_amount[]"),
            recipe_form.getlist("ingredient_unit[]"),
        )
    ]
    raw_steps = [
        {
            "desc": desc,
            "image_url": image_url,
        }
        for desc, image_url in zip(
            recipe_form.getlist("step_desc[]"),
            recipe_form.getlist("step_image_url[]"),
        )
    ]
    return {
        "title": raw_title,
        "category": raw_category,
        "cook_time": raw_cook_time,
        "ingredients": raw_ingredients,
        "steps": raw_steps,
    }


def validate_recipe_form(recipe_form_data):
    errors = []

    if not recipe_form_data["title"]:
        errors.append(
            "Название блюда обязательно для заполнения"
        )

    try:
        recipe_form_data["category"] = RecipeCategory(
            recipe_form_data["category"]
        )
    except ValueError:
        errors.append(
            "Категория (строка из выпадающего списка) обязательна для заполнения"
        )

    try:
        recipe_form_data["cook_time"] = int(recipe_form_data["cook_time"])

        if recipe_form_data["cook_time"] < 1:
            raise ValueError
    except ValueError:
        errors.append(
            "Время готовки (натуральное число) обязательно для заполнения"
        )

    if not recipe_form_data["ingredients"]:
        errors.append(
            "В рецепте должен быть хотя бы один ингредиент"
        )

    for raw_ingredient in recipe_form_data["ingredients"]:
        raw_ingredient["name"] = raw_ingredient["name"].strip()

        if not raw_ingredient["name"]:
            errors.append(
                "Название ингредиента обязательно для заполнения"
            )

        try:
            raw_ingredient["amount"] = float(raw_ingredient["amount"])

            if raw_ingredient["amount"] <= 0:
                raise ValueError
        except ValueError:
            errors.append(
                "Кол-во ингредиента (положительное число) обязательно для заполнения"
            )

        try:
            raw_ingredient["unit"] = IngredientUnit(raw_ingredient["unit"])
        except ValueError:
            errors.append(
                "Единица измерения ингредиента (строка из выпадающего списка) обязательна для заполнения"
            )

    if not recipe_form_data["steps"]:
        errors.append(
            "В рецепте должен быть хотя бы один шаг приготовления"
        )

    for raw_step in recipe_form_data["steps"]:
        raw_step["desc"] = raw_step["desc"].strip()

        if not raw_step["desc"]:
            errors.append(
                "Описание шага приготовления обязательно для заполнения"
            )

        raw_step["image_url"] = raw_step["image_url"].strip()

        if not raw_step["image_url"]:
            raw_step["image_url"] = None

    return errors


@app.route("/add", methods=["GET", "POST"])
def add_recipe():
    if request.method == "POST":
        recipe_form_data = parse_recipe_form(request.form)
        errors = validate_recipe_form(recipe_form_data)

        if errors:
            return render_template(
                "add_recipe.html",
                errors=errors,
                recipe_form_data=recipe_form_data,
                category_lst=RecipeCategory,
                unit_lst=IngredientUnit,
            )

        ingredients = [
            Ingredient(
                name=ingredient["name"],
                amount=ingredient["amount"],
                unit=ingredient["unit"],
            )
            for ingredient in recipe_form_data["ingredients"]
        ]
        steps = [
            RecipeStep(
                desc=step["desc"],
                image_url=step["image_url"],
            )
            for step in recipe_form_data["steps"]
        ]

        try:
            create_recipe(
                title=recipe_form_data["title"],
                category=recipe_form_data["category"],
                cook_time=recipe_form_data["cook_time"],
                ingredients=ingredients,
                steps=steps,
            )
        except sqlite3.Error:
            errors.append("Ошибка базы данных при сохранении рецепта. Попробуйте снова.")
            return render_template(
                "add_recipe.html",
                errors=errors,
                recipe_form_data=recipe_form_data,
                category_lst=RecipeCategory,
                unit_lst=IngredientUnit,
            )

        return redirect(url_for("index"))

    return render_template(
        "add_recipe.html",
        recipe_form_data={},
        category_lst=RecipeCategory,
        unit_lst=IngredientUnit,
    )


@app.route("/edit/<int:recipe_id>", methods=["GET", "POST"])
def edit_recipe(recipe_id):
    try:
        recipe = get_recipe_by_id(recipe_id)
    except sqlite3.Error:
        abort(500)

    if recipe is None:
        abort(404)

    if request.method == "POST":
        recipe_form_data = parse_recipe_form(request.form)
        errors = validate_recipe_form(recipe_form_data)

        if errors:
            return render_template(
                "edit_recipe.html",
                recipe_id=recipe_id,
                errors=errors,
                recipe_form_data=recipe_form_data,
                category_lst=RecipeCategory,
                unit_lst=IngredientUnit,
            )

        ingredients = [
            Ingredient(
                name=ingredient["name"],
                amount=ingredient["amount"],
                unit=ingredient["unit"],
            )
            for ingredient in recipe_form_data["ingredients"]
        ]
        steps = [
            RecipeStep(
                desc=step["desc"],
                image_url=step["image_url"],
            )
            for step in recipe_form_data["steps"]
        ]

        try:
            updated = update_recipe(
                recipe_id=recipe_id,
                title=recipe_form_data["title"],
                category=recipe_form_data["category"],
                cook_time=recipe_form_data["cook_time"],
                ingredients=ingredients,
                steps=steps,
            )
            if not updated:
                abort(404)
        except sqlite3.Error:
            errors.append("Ошибка базы данных при обновлении рецепта. Попробуйте снова.")
            return render_template(
                "edit_recipe.html",
                recipe_id=recipe_id,
                errors=errors,
                recipe_form_data=recipe_form_data,
                category_lst=RecipeCategory,
                unit_lst=IngredientUnit,
            )

        return redirect(url_for("recipe_detail", recipe_id=recipe_id))

    ingredients = [
        {
            "name": ingredient.name,
            "amount": ingredient.amount,
            "unit": ingredient.unit,
        }
        for ingredient in recipe.ingredients
    ]
    steps = [
        {
            "desc": step.desc,
            "image_url": "" if step.image_url is None else step.image_url,
        }
        for step in recipe.steps
    ]

    recipe_form_data = {
        "title": recipe.title,
        "category": recipe.category,
        "cook_time": recipe.cook_time,
        "ingredients": ingredients,
        "steps": steps,
    }

    return render_template(
        "edit_recipe.html",
        recipe_id=recipe_id,
        recipe_form_data=recipe_form_data,
        category_lst=RecipeCategory,
        unit_lst=IngredientUnit,
    )


@app.post("/delete/<int:recipe_id>")
def delete_recipe_handler(recipe_id):
    try:
        deleted = delete_recipe(recipe_id)
    except sqlite3.Error:
        abort(500)

    if not deleted:
        abort(404)

    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(error):
    return render_template("not_found.html"), 404


@app.errorhandler(400)
def bad_request(error):
    return render_template("bad_request.html"), 400


@app.errorhandler(500)
def internal_server_error(error):
    return "Внутренняя ошибка сервера при работе с базой данных.", 500

if __name__ == "__main__":
    app.run(debug=True)