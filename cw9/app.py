#!/usr/bin/env python3
from functools import wraps
import sqlite3
from werkzeug.security import check_password_hash

from cachelib.file import FileSystemCache
from flask import (
    abort,
    Flask,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_session import Session

from database import (
    create_recipe,
    create_user,
    delete_recipe,
    get_all_recipes,
    get_recipe_by_id,
    get_user_by_email,
    get_user_by_id,
    init_db,
    update_recipe,
)
from model import (
    ALL_RECIPE_CATEGORY_OPTION,
    RECIPE_CATEGORY_OPTIONS,
    RECIPE_SORT_OPTIONS,
    IngredientUnit,
    RecipeCategory,
)


app = Flask(__name__)
app.config["SESSION_TYPE"] = "cachelib"
app.config["SESSION_CACHELIB"] = FileSystemCache(
    cache_dir="flask_session",
    threshold=500,
)
Session(app)

init_db()

# четко
def get_user():
    user_id = session.get("user_id")

    if user_id is None:
        return

    try:
        user = get_user_by_id(user_id)
    except sqlite3.Error:
        abort(500)

    return user

# четко
def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user = get_user()

        if user is None:
            return redirect(url_for("login"))

        return view(user, *args, **kwargs)

    return wrapped_view

# четко
@app.route("/login", methods=["GET", "POST"])
def login():
    existing_user = get_user()

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        login_form_data = {"email": email, "password": password}

        errors = []

        if not email:
            errors.append("Почта обязательна для заполнения")

        if not password:
            errors.append("Пароль обязателен для заполнения")

        try:
            user = get_user_by_email(email)
        except sqlite3.Error:
            abort(500)

        if not user:
            errors.append("Неверная почта")
        elif not check_password_hash(user.password_hash, password):
            errors.append("Неверный пароль")

        if errors:
            return render_template(
                "login.html",
                user=existing_user,
                errors=errors,
                login_form_data=login_form_data,
            )

        session.clear()
        session["user_id"] = user.id

        return redirect(url_for("index"))

    return render_template("login.html", user=existing_user)

# четко
@app.route("/logout")
@login_required
def logout(user):
    session.clear()
    return redirect(url_for("index"))

# четко
@app.route("/register", methods=["GET", "POST"])
def register():
    existing_user = get_user()

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()

        register_form_data = {
            "username": username,
            "email": email,
            "password": password,
            "confirm_password": confirm_password,
        }

        errors = []

        if not username:
            errors.append("Имя пользователя обязательно для заполнения")

        if not email:
            errors.append("Почта обязательна для заполнения")

        try:
            user = get_user_by_email(email)
        except sqlite3.Error:
            abort(500)

        if user:
            errors.append("Пользователь с этой почтой уже есть")

        if not password:
            errors.append("Пароль обязателен для заполнения")

        if not confirm_password:
            errors.append("Подтверждение пароля обязательно для заполнения")

        if password != confirm_password:
            errors.append("Пароль и подтверждение пароля не совпадают")

        if errors:
            return render_template(
                "register.html",
                user=existing_user,
                errors=errors,
                register_form_data=register_form_data,
            )

        try:
            create_user(register_form_data)
        except sqlite3.Error:
            abort(500)

        return redirect(url_for("login"))

    return render_template("register.html", user=existing_user)

# четко
@app.route("/")
def index():
    user = get_user()

    search_query = request.args.get("search_query", "").strip()
    category = request.args.get("category", ALL_RECIPE_CATEGORY_OPTION).strip()
    sort = request.args.get("sort", "Новые",).strip()

    if category not in RECIPE_CATEGORY_OPTIONS:
        abort(400)

    if sort not in RECIPE_SORT_OPTIONS:
        abort(400)

    try:
        recipes = get_all_recipes(
            search_query=search_query,
            category=category,
            sort=sort,
        )
    except sqlite3.Error:
        abort(500)

    return render_template(
        "index.html",
        user=user,
        category_lst=RECIPE_CATEGORY_OPTIONS,
        sort_lst=RECIPE_SORT_OPTIONS,
        search_query=search_query,
        category=category,
        sort=sort,
        recipes=recipes,
    )

# четко
@app.route("/recipe/<int:recipe_id>")
def recipe_detail(recipe_id):
    user = get_user()

    try:
        recipe = get_recipe_by_id(recipe_id)
    except sqlite3.Error:
        abort(500)

    if recipe is None:
        abort(404)

    return render_template("recipe_detail.html", user=user, recipe=recipe)

# четко
def parse_recipe_form(recipe_form):
    title = recipe_form.get("title", "").strip()
    category = recipe_form.get("category", "").strip()
    cook_time = recipe_form.get("cook_time", "").strip()

    ingredient_names = recipe_form.getlist("ingredient_names[]")
    ingredient_amounts = recipe_form.getlist("ingredient_amounts[]")
    ingredient_units = recipe_form.getlist("ingredient_units[]")

    ingredients = []

    for name, amount, unit in zip(ingredient_names, ingredient_amounts, ingredient_units):
        ingredients.append(
            {
                "name": name.strip(),
                "amount": amount.strip(),
                "unit": unit.strip(),
            }
        )

    step_descs = recipe_form.getlist("step_descs[]")
    step_image_urls = recipe_form.getlist("step_image_urls[]")

    steps = []

    for desc, image_url in zip(step_descs, step_image_urls):
        steps.append(
            {
                "desc": desc.strip(),
                "image_url": image_url.strip(),
            }
        )

    recipe_form_data = {
        "title": title,
        "category": category,
        "cook_time": cook_time,
        "ingredients": ingredients,
        "steps": steps,
    }

    return recipe_form_data

# четко
def validate_recipe_form_data(recipe_form_data):
    errors = []

    if not recipe_form_data["title"]:
        errors.append(
            "Название блюда обязательно для заполнения"
        )

    try:
        RecipeCategory(recipe_form_data["category"])
    except ValueError:
        errors.append(
            "Категория (строка из выпадающего списка) обязательна для заполнения"
        )

    try:
        cook_time = int(recipe_form_data["cook_time"])

        if cook_time < 1:
            raise ValueError
    except ValueError:
        errors.append(
            "Время готовки (натуральное число) обязательно для заполнения"
        )

    if not recipe_form_data["ingredients"]:
        errors.append(
            "В рецепте должен быть хотя бы один ингредиент"
        )

    for ingredient in recipe_form_data["ingredients"]:
        if not ingredient["name"]:
            errors.append(
                "Название ингредиента обязательно для заполнения"
            )

        try:
            amount = float(ingredient["amount"])

            if amount <= 0:
                raise ValueError
        except ValueError:
            errors.append(
                "Кол-во (положительное число) обязательно для заполнения"
            )

        try:
            IngredientUnit(ingredient["unit"])
        except ValueError:
            errors.append(
                "Единица измерения (строка из выпадающего списка) обязательна для заполнения"
            )

    if not recipe_form_data["steps"]:
        errors.append(
            "В рецепте должен быть хотя бы один шаг приготовления"
        )

    for step in recipe_form_data["steps"]:
        if not step["desc"]:
            errors.append(
                "Описание обязательно для заполнения"
            )

    return errors

# четко
@app.route("/recipe/add", methods=["GET", "POST"])
@login_required
def add_recipe(user):
    if request.method == "POST":
        recipe_form_data = parse_recipe_form(request.form)
        errors = validate_recipe_form_data(recipe_form_data)

        if errors:
            return render_template(
                "add_recipe.html",
                user=user,
                category_lst=RecipeCategory,
                unit_lst=IngredientUnit,
                errors=errors,
                recipe_form_data=recipe_form_data,
            )

        try:
            recipe_id = create_recipe(user.id, recipe_form_data)
        except sqlite3.Error:
            abort(500)

        return redirect(url_for("recipe_detail", recipe_id=recipe_id))

    return render_template(
        "add_recipe.html",
        user=user,
        category_lst=RecipeCategory,
        unit_lst=IngredientUnit,
    )

# четко
@app.route("/recipe/edit/<int:recipe_id>", methods=["GET", "POST"])
@login_required
def edit_recipe(user, recipe_id):
    try:
        recipe = get_recipe_by_id(recipe_id)
    except sqlite3.Error:
        abort(500)

    if recipe is None:
        abort(404)

    if user.id != recipe.author.id:
        abort(403)

    ingredients = []

    for ingredient in recipe.ingredients:
        ingredients.append(
            {
                "name": ingredient.name,
                "amount": str(ingredient.amount),
                "unit": ingredient.unit,
            }
        )

    steps = []

    for step in recipe.steps:
        steps.append(
            {
                "desc": step.desc,
                "image_url": step.image_url,
            }
        )

    recipe_form_data = {
        "title": recipe.title,
        "category": recipe.category,
        "cook_time": recipe.cook_time,
        "ingredients": ingredients,
        "steps": steps,
    }

    if request.method == "POST":
        recipe_form_data = parse_recipe_form(request.form)
        errors = validate_recipe_form_data(recipe_form_data)

        if errors:
            return render_template(
                "edit_recipe.html",
                user=user,
                category_lst=RecipeCategory,
                unit_lst=IngredientUnit,
                errors=errors,
                recipe_form_data=recipe_form_data,
            )

        try:
            update_recipe(recipe_id, recipe_form_data)
        except sqlite3.Error:
            abort(500)

        return redirect(url_for("recipe_detail", recipe_id=recipe_id))

    return render_template(
        "edit_recipe.html",
        user=user,
        category_lst=RecipeCategory,
        unit_lst=IngredientUnit,
        recipe_id=recipe_id,
        recipe_form_data=recipe_form_data,
    )

# четко
@app.post("/recipe/remove/<int:recipe_id>")
@login_required
def remove_recipe(user, recipe_id):
    try:
        recipe = get_recipe_by_id(recipe_id)
    except sqlite3.Error:
        abort(500)

    if recipe is None:
        abort(404)

    if user.id != recipe.author.id:
        abort(403)

    try:
        delete_recipe(recipe_id)
    except sqlite3.Error:
        abort(500)

    return redirect(url_for("index"))

# четко
@app.errorhandler(400)
def bad_request(error):
    user = get_user()

    return render_template(
        "error.html",
        user=user,
        title="400",
        desc="Некорректный запрос",
    ), 400

# четко
@app.errorhandler(403)
def forbidden(error):
    user = get_user()

    return render_template(
        "error.html",
        user=user,
        title="403",
        desc="Доступ запрещен",
    ), 403

# четко
@app.errorhandler(404)
def not_found(error):
    user = get_user()

    return render_template(
        "error.html",
        user=user,
        title="404",
        desc="Страница не найдена",
    ), 404

# четко
@app.errorhandler(500)
def internal_server_error(error):
    user = get_user()

    return render_template(
        "error.html",
        user=user,
        title="500",
        desc="Внутренняя ошибка сервера при работе с базой данных",
    ), 500

if __name__ == "__main__":
    app.run(debug=True)