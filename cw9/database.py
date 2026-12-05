#!/usr/bin/env python3
import sqlite3
from werkzeug.security import generate_password_hash

from model import (
    Ingredient,
    IngredientUnit,
    Recipe,
    RecipeCategory,
    RecipeStep,
    User,
)


DB_PATH = "recipes.db"

SQL_SORT_RULES = {
    "Новые": "r.id DESC",
    "Старые": "r.id ASC",
    "Быстрые": "r.cook_time ASC",
    "Долгие": "r.cook_time DESC",
}

INITIAL_USER_DATA = {
    "email": "vmnurtdinova@kpfu.ru",
    "password": "1234",
    "username": "Виктория",
}
INITIAL_RECIPES =[
    {
        "title": "Яйцо пашот в микроволновке",
        "category": RecipeCategory.BREAKFAST,
        "cook_time": "3",
        "ingredients": [
            {
                "name": "Куриное яйцо",
                "amount": "60",
                "unit": IngredientUnit.GRAM,
            },
            {
                "name": "Вода",
                "amount": "100",
                "unit": IngredientUnit.MILLILITER,
            },
        ],
        "steps": [
            {
                "desc": "Налейте холодную воду в небольшую кружку. Добавьте соль и перемешайте до растворения.",
                "image_url": "https://i.ibb.co/zq0cM0t/recipe-1-step-1.png",
            },
            {
                "desc": "Аккуратно разбейте в кружку яйцо, чтобы не повредить желток. Поставьте емкость в микроволновку на максимальную мощность на 2 минуты.",
                "image_url": "https://i.ibb.co/SDFDvQvr/recipe-1-step-2.png",
            },
            {
                "desc": "На тарелку выложите лист салата, а сверху положите готовое яйцо, приготовленное в микроволновке в кружке, пашот.",
                "image_url": "https://i.ibb.co/67bB38GS/recipe-1-step-3.png",
            },
        ],
    },
    {
        "title": "Овощной салат с зерненым творогом и песто",
        "category": RecipeCategory.LUNCH,
        "cook_time": "5",
        "ingredients": [
            {
                "name": "Помидор",
                "amount": "2",
                "unit": IngredientUnit.PIECE,
            },
            {
                "name": "Зерненый творог в сливках",
                "amount": "60",
                "unit": IngredientUnit.GRAM,
            },
            {
                "name": "Соус песто",
                "amount": "15",
                "unit": IngredientUnit.MILLILITER,
            },
            {
                "name": "Кинза",
                "amount": "0.5",
                "unit": IngredientUnit.PIECE,
            },
            {
                "name": "Красный лук",
                "amount": "0.25",
                "unit": IngredientUnit.PIECE,
            },
        ],
        "steps": [
            {
                "desc": "Нарежьте помидоры на 6–8 частей, удалив плодоножку. Нарежьте лук тонкими кольцами, разделите их пальцами.",
                "image_url": "https://i.ibb.co/ZpGLmBPT/recipe-2-step-1.png",
            },
            {
                "desc": "Смешайте в большой миске помидоры, лук и творог без сливок. Мелко порубите кинзу и добавьте в салат.",
                "image_url": "https://i.ibb.co/vvhpxJwb/recipe-2-step-2.png",
            },
            {
                "desc": "Заправьте соусом песто и добавьте немного соли.",
                "image_url": "https://i.ibb.co/rGh4mMB5/recipe-2-step-3.png",
            },
        ],
    },
    {
        "title": "Говяжий язык с миксом из салатной зелени",
        "category": RecipeCategory.DINNER,
        "cook_time": "5",
        "ingredients": [
            {
                "name": "Говяжий язык",
                "amount": "40",
                "unit": IngredientUnit.GRAM,
            },
            {
                "name": "Салатная смесь",
                "amount": "40",
                "unit": IngredientUnit.GRAM,
            },
            {
                "name": "Оливковое масло",
                "amount": "5",
                "unit": IngredientUnit.MILLILITER,
            },
            {
                "name": "Лимонный сок",
                "amount": "5",
                "unit": IngredientUnit.MILLILITER,
            },
        ],
        "steps": [
            {
                "desc": "Нарежьте отварной говяжий язык тонкими ломтиками. Выложите на тарелку.",
                "image_url": "https://i.ibb.co/ymm2TW8z/recipe-3-step-1.png",
            },
            {
                "desc": "Выложите микс салатов в миску, посыпьте солью. Смешайте в небольшой пиале масло с лимонным соком и перцем.",
                "image_url": "https://i.ibb.co/twKbQ1J2/recipe-3-step-2.png",
            },
            {
                "desc": "Полейте салатный микс заправкой. Перемешайте и положите на тарелку рядом с нарезанным языком.",
                "image_url": "https://i.ibb.co/DHtyLJSW/recipe-3-step-3.png",
            },
        ],
    },
]

# четко
def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

# четко
def init_db():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            username TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            cook_time INTEGER NOT NULL,
            FOREIGN KEY (author_id)
                REFERENCES users (id)
                    ON DELETE CASCADE
                    ON UPDATE CASCADE
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ingredients (
            recipe_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            amount REAL NOT NULL,
            unit TEXT NOT NULL,
            FOREIGN KEY (recipe_id)
                REFERENCES recipes (id)
                    ON DELETE CASCADE
                    ON UPDATE CASCADE
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recipe_steps (
            recipe_id INTEGER NOT NULL,
            desc TEXT NOT NULL,
            image_url TEXT,
            FOREIGN KEY (recipe_id)
                REFERENCES recipes (id)
                    ON DELETE CASCADE
                    ON UPDATE CASCADE
        )
    """)

    conn.commit()

    user_count = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]

    conn.close()

    if user_count == 0:
        seed_initial_data()

# четко
def seed_initial_data():
    initial_user_id = create_user(INITIAL_USER_DATA)

    for recipe in INITIAL_RECIPES:
        create_recipe(initial_user_id, recipe)

# четко
def create_user(register_form_data):
    conn = connect_db()
    cursor = conn.cursor()

    password_hash = generate_password_hash(register_form_data["password"])

    cursor.execute(
        """
        INSERT INTO users (
            email,
            password_hash,
            username
        )
        VALUES (?, ?, ?)
        """,
        (
            register_form_data["email"],
            password_hash,
            register_form_data["username"],
        ),
    )

    conn.commit()

    user_id = cursor.lastrowid

    conn.close()

    return user_id

# четко
def get_user_by_id(user_id):
    with connect_db() as conn:
        cursor = conn.cursor()

        user_row = cursor.execute(
            """
            SELECT email, password_hash, username
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

        if user_row is None:
            return

        user = User(
            id=user_id,
            email=user_row["email"],
            password_hash=user_row["password_hash"],
            username=user_row["username"],
        )

        return user

# четко
def get_user_by_email(email):
    with connect_db() as conn:
        cursor = conn.cursor()

        user_row = cursor.execute(
            """
            SELECT id, password_hash, username
            FROM users
            WHERE email = ?
            """,
            (email,),
        ).fetchone()

    if user_row is None:
        return
    
    user = User(
        id=user_row["id"],
        email=email,
        password_hash=user_row["password_hash"],
        username=user_row["username"],
    )

    return user

# четко
def create_recipe(user_id, recipe_form_data):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO recipes (
            author_id,
            title,
            category,
            cook_time
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            user_id,
            recipe_form_data["title"],
            recipe_form_data["category"],
            recipe_form_data["cook_time"],
        ),
    )

    recipe_id = cursor.lastrowid

    for ingredient in recipe_form_data["ingredients"]:
        cursor.execute(
            """
            INSERT INTO ingredients (
                recipe_id,
                name,
                amount,
                unit
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                recipe_id,
                ingredient["name"],
                ingredient["amount"],
                ingredient["unit"],
            ),
        )

    for step in recipe_form_data["steps"]:
        cursor.execute(
            """
            INSERT INTO recipe_steps (
                recipe_id,
                desc,
                image_url
            )
            VALUES (?, ?, ?)
            """,
            (recipe_id, step["desc"], step["image_url"]),
        )

    conn.commit()
    conn.close()

    return recipe_id

# четко
def get_all_recipes(search_query = "", category = "Все", sort = "Новые"):
    conditions = []
    params = []

    if search_query:
        conditions.append("(r.title LIKE ? OR i.name LIKE ?)")
        params.extend((f"%{search_query}%", f"%{search_query}%"))

    if category != "Все":
        conditions.append("category = ?")
        params.append(category)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    order_clause = SQL_SORT_RULES.get(sort, "r.id DESC")

    with connect_db() as conn:
        cursor = conn.cursor()

        recipe_rows = cursor.execute(
            f"""
            SELECT DISTINCT r.id AS recipe_id,
                r.title,
                r.category,
                r.cook_time,
                u.id AS user_id,
                u.email,
                u.password_hash,
                u.username
            FROM recipes r
            JOIN users u ON u.id = r.author_id
            JOIN ingredients i ON r.id = i.recipe_id
            {where_clause}
            ORDER BY {order_clause}
            """,
            params,
        ).fetchall()

        if not recipe_rows:
            return []

        recipes = {}

        for row in recipe_rows:
            recipe = Recipe(
                id=row["recipe_id"],
                author=User(
                    id=row["user_id"],
                    email=row["email"],
                    password_hash=row["password_hash"],
                    username=row["username"],
                ),
                title=row["title"],
                category=RecipeCategory(row["category"]),
                cook_time=row["cook_time"],
                ingredients=[],
                steps=[],
            )
            recipes[row["recipe_id"]] = recipe

        placeholders = ", ".join(["?"] * len(recipes))
        recipe_ids = tuple(recipes.keys())

        ingredient_rows = cursor.execute(
            f"SELECT * FROM ingredients WHERE recipe_id IN ({placeholders})",
            recipe_ids,
        ).fetchall()

        for row in ingredient_rows:
            recipes[row["recipe_id"]].ingredients.append(
                Ingredient(
                    name=row["name"],
                    amount=row["amount"],
                    unit=IngredientUnit(row["unit"]),
                )
            )

        step_rows = cursor.execute(
            f"SELECT * FROM recipe_steps WHERE recipe_id IN ({placeholders})",
            recipe_ids
        ).fetchall()

        for row in step_rows:
            recipes[row["recipe_id"]].steps.append(
                RecipeStep(
                    desc=row["desc"],
                    image_url=row["image_url"],
                )
            )

        return list(recipes.values())

# четко
def get_recipe_by_id(recipe_id):
    with connect_db() as conn:
        cursor = conn.cursor()

        recipe_row = cursor.execute(
            """
            SELECT r.title,
                r.category,
                r.cook_time,
                u.id AS user_id,
                u.email,
                u.password_hash,
                u.username
            FROM recipes r
            JOIN users u ON u.id = r.author_id
            WHERE r.id = ?
            """,
            (recipe_id,),
        ).fetchone()

        if recipe_row is None:
            return

        recipe = Recipe(
            id=recipe_id,
            author=User(
                id=recipe_row["user_id"],
                email=recipe_row["email"],
                password_hash=recipe_row["password_hash"],
                username=recipe_row["username"],
            ),
            title=recipe_row["title"],
            category=RecipeCategory(recipe_row["category"]),
            cook_time=recipe_row["cook_time"],
            ingredients=[],
            steps=[],
        )

        ingredient_rows = cursor.execute(
            """
            SELECT name,
                amount,
                unit
            FROM ingredients
            WHERE recipe_id = ?
            """,
            (recipe_id,),
        ).fetchall()

        for row in ingredient_rows:
            recipe.ingredients.append(
                Ingredient(
                    name=row["name"],
                    amount=row["amount"],
                    unit=IngredientUnit(row["unit"]),
                )
            )

        step_rows = cursor.execute(
            "SELECT desc, image_url FROM recipe_steps WHERE recipe_id = ?",
            (recipe_id,),
        ).fetchall()

        for row in step_rows:
            recipe.steps.append(
                RecipeStep(
                    desc=row["desc"],
                    image_url=row["image_url"],
                )
            )

        return recipe

# четко
def update_recipe(recipe_id, recipe_form_data):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE recipes
        SET title = ?, category = ?, cook_time = ?
        WHERE id = ?
        """,
        (
            recipe_form_data["title"],
            recipe_form_data["category"],
            recipe_form_data["cook_time"],
            recipe_id,
        ),
    )

    cursor.execute(
        "DELETE FROM ingredients WHERE recipe_id = ?",
        (recipe_id,),
    )
    cursor.execute(
        "DELETE FROM recipe_steps WHERE recipe_id = ?",
        (recipe_id,),
    )

    for ingredient in recipe_form_data["ingredients"]:
        cursor.execute(
            """
            INSERT INTO ingredients (
                recipe_id,
                name,
                amount,
                unit
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                recipe_id,
                ingredient["name"],
                ingredient["amount"],
                ingredient["unit"],
            ),
        )

    for step in recipe_form_data["steps"]:
        cursor.execute(
            """
            INSERT INTO recipe_steps (
                recipe_id,
                desc,
                image_url
            )
            VALUES (?, ?, ?)
            """,
            (recipe_id, step["desc"], step["image_url"]),
        )

    conn.commit()
    conn.close()

# четко
def delete_recipe(recipe_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM recipes WHERE id = ?",
        (recipe_id,),
    )

    conn.commit()
    conn.close()