import sqlite3

from model import (
    Ingredient,
    IngredientUnit,
    Recipe,
    RecipeCategory,
    RecipeStep,
)


DB_PATH = "recipes.db"

SQL_SORT_RULES = {
    "Новые": "id DESC",
    "Старые": "id ASC",
    "Быстрые": "cook_time ASC",
    "Долгие": "cook_time DESC",
}

INITIAL_RECIPES = [
    Recipe(
        id=1,
        title="Яйцо пашот в микроволновке",
        category=RecipeCategory.BREAKFAST,
        cook_time=3,
        ingredients=[
            Ingredient(
                name="Куриное яйцо",
                amount=60,
                unit=IngredientUnit.GRAM,
            ),
            Ingredient(
                name="Вода",
                amount=100,
                unit=IngredientUnit.MILLILITER,
            ),
        ],
        steps=[
            RecipeStep(
                desc="Налейте холодную воду в небольшую кружку. Добавьте соль и перемешайте до растворения.",
                image_url="https://i.ibb.co/zq0cM0t/recipe-1-step-1.png",
            ),
            RecipeStep(
                desc="Аккуратно разбейте в кружку яйцо, чтобы не повредить желток. Поставьте емкость в микроволновку на максимальную мощность на 2 минуты.",
                image_url="https://i.ibb.co/SDFDvQvr/recipe-1-step-2.png",
            ),
            RecipeStep(
                desc="На тарелку выложите лист салата, а сверху положите готовое яйцо, приготовленное в микроволновке в кружке, пашот.",
                image_url="https://i.ibb.co/67bB38GS/recipe-1-step-3.png",
            ),
        ],
    ),
    Recipe(
        id=2,
        title="Овощной салат с зерненым творогом и песто",
        category=RecipeCategory.LUNCH,
        cook_time=5,
        ingredients=[
            Ingredient(
                name="Помидор",
                amount=2,
                unit=IngredientUnit.PIECE,
            ),
            Ingredient(
                name="Зерненый творог в сливках",
                amount=60,
                unit=IngredientUnit.GRAM,
            ),
            Ingredient(
                name="Соус песто",
                amount=15,
                unit=IngredientUnit.MILLILITER,
            ),
            Ingredient(
                name="Кинза",
                amount=0.5,
                unit=IngredientUnit.PIECE,
            ),
            Ingredient(
                name="Красный лук",
                amount=0.25,
                unit=IngredientUnit.PIECE,
            ),
        ],
        steps=[
            RecipeStep(
                desc="Нарежьте помидоры на 6–8 частей, удалив плодоножку. Нарежьте лук тонкими кольцами, разделите их пальцами.",
                image_url="https://i.ibb.co/ZpGLmBPT/recipe-2-step-1.png",
            ),
            RecipeStep(
                desc="Смешайте в большой миске помидоры, лук и творог без сливок. Мелко порубите кинзу и добавьте в салат.",
                image_url="https://i.ibb.co/vvhpxJwb/recipe-2-step-2.png",
            ),
            RecipeStep(
                desc="Заправьте соусом песто и добавьте немного соли.",
                image_url="https://i.ibb.co/rGh4mMB5/recipe-2-step-3.png",
            ),
        ],
    ),
    Recipe(
        id=3,
        title="Говяжий язык с миксом из салатной зелени",
        category=RecipeCategory.DINNER,
        cook_time=5,
        ingredients=[
            Ingredient(
                name="Говяжий язык",
                amount=40,
                unit=IngredientUnit.GRAM,
            ),
            Ingredient(
                name="Салатная смесь",
                amount=40,
                unit=IngredientUnit.GRAM,
            ),
            Ingredient(
                name="Оливковое масло",
                amount=5,
                unit=IngredientUnit.MILLILITER,
            ),
            Ingredient(
                name="Лимонный сок",
                amount=5,
                unit=IngredientUnit.MILLILITER,
            ),
        ],
        steps=[
            RecipeStep(
                desc="Нарежьте отварной говяжий язык тонкими ломтиками. Выложите на тарелку.",
                image_url="https://i.ibb.co/ymm2TW8z/recipe-3-step-1.png",
            ),
            RecipeStep(
                desc="Выложите микс салатов в миску, посыпьте солью. Смешайте в небольшой пиале масло с лимонным соком и перцем.",
                image_url="https://i.ibb.co/twKbQ1J2/recipe-3-step-2.png",
            ),
            RecipeStep(
                desc="Полейте салатный микс заправкой. Перемешайте и положите на тарелку рядом с нарезанным языком.",
                image_url="https://i.ibb.co/DHtyLJSW/recipe-3-step-3.png",
            ),
        ],
    ),
]


def connect_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db():
    with connect_db() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                cook_time INTEGER NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ingredients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipe_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                unit TEXT NOT NULL,
                FOREIGN KEY (recipe_id)
                    REFERENCES recipes (id)
                        ON DELETE CASCADE
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recipe_steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipe_id INTEGER NOT NULL,
                step_order INTEGER NOT NULL,
                desc TEXT NOT NULL,
                image_url TEXT,
                FOREIGN KEY (recipe_id)
                    REFERENCES recipes (id)
                        ON DELETE CASCADE
            )
        """)

        count = cursor.execute("SELECT COUNT(*) FROM recipes").fetchone()[0]

        if count == 0:
            seed_initial_data()


def seed_initial_data():
    for recipe in INITIAL_RECIPES:
        create_recipe(
            recipe.title,
            recipe.category,
            recipe.cook_time,
            recipe.ingredients,
            recipe.steps,
        )


def create_recipe(
    title: str,
    category: RecipeCategory,
    cook_time: int,
    ingredients: list[Ingredient],
    steps: list[RecipeStep]
) -> int:
    with connect_db() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO recipes (
                title,
                category,
                cook_time
            )
            VALUES (?, ?, ?)
            """,
            (title, category, cook_time),
        )
        recipe_id = cursor.lastrowid

        for ingredient in ingredients:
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
                    ingredient.name,
                    ingredient.amount,
                    ingredient.unit,
                ),
            )

        for step_order, step in enumerate(steps, start=1):
            cursor.execute(
                """
                INSERT INTO recipe_steps (
                    recipe_id,
                    step_order,
                    desc,
                    image_url
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    recipe_id,
                    step_order,
                    step.desc,
                    step.image_url,
                ),
            )

        return recipe_id


def get_all_recipes(
    search_query: str = "",
    category: str = "Все",
    sort: str = "Новые",
) -> list[Recipe]:
    order_clause = SQL_SORT_RULES.get(sort, "id DESC")

    conditions = []
    params = []

    if search_query:
        conditions.append("LOWER(title) LIKE ?")
        params.append(f"%{search_query.lower()}%")

    if category != "Все":
        conditions.append("category = ?")
        params.append(category)

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    with connect_db() as conn:
        cursor = conn.cursor()

        recipe_rows = cursor.execute(
            f"SELECT id, title, category, cook_time FROM recipes {where_clause} ORDER BY {order_clause}",
            params,
        ).fetchall()

        if not recipe_rows:
            return []

        recipes = {
            row["id"]: Recipe(
                id=row["id"],
                title=row["title"],
                category=RecipeCategory(row["category"]),
                cook_time=row["cook_time"],
                ingredients=[],
                steps=[],
            )
            for row in recipe_rows
        }

        placeholders = ", ".join(["?"] * len(recipes))
        recipe_ids = tuple(recipes.keys())

        for row in cursor.execute(
            f"SELECT recipe_id, name, amount, unit FROM ingredients WHERE recipe_id IN ({placeholders})",
            recipe_ids,
        ):
            recipes[row["recipe_id"]].ingredients.append(
                Ingredient(
                    name=row["name"],
                    amount=row["amount"],
                    unit=IngredientUnit(row["unit"]),
                )
            )

        for row in cursor.execute(
            f"SELECT recipe_id, desc, image_url FROM recipe_steps WHERE recipe_id IN ({placeholders}) ORDER BY step_order ASC",
            recipe_ids,
        ):
            recipes[row["recipe_id"]].steps.append(
                RecipeStep(
                    desc=row["desc"],
                    image_url=row["image_url"],
                )
            )

        return list(recipes.values())


def get_recipe_by_id(recipe_id: int) -> Recipe | None:
    with connect_db() as conn:
        cursor = conn.cursor()

        recipe_row = cursor.execute(
            "SELECT title, category, cook_time FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()

        if recipe_row is None:
            return

        ingredient_rows = cursor.execute(
            "SELECT name, amount, unit FROM ingredients WHERE recipe_id = ?",
            (recipe_id,),
        ).fetchall()

        step_rows = cursor.execute(
            "SELECT desc, image_url FROM recipe_steps WHERE recipe_id = ? ORDER BY step_order ASC",
            (recipe_id,),
        ).fetchall()

        return Recipe(
            id=recipe_id,
            title=recipe_row["title"],
            category=RecipeCategory(recipe_row["category"]),
            cook_time=recipe_row["cook_time"],
            ingredients=[
                Ingredient(
                    name=row["name"],
                    amount=row["amount"],
                    unit=IngredientUnit(row["unit"]),
                ) for row in ingredient_rows
            ],
            steps=[
                RecipeStep(
                    desc=row["desc"],
                    image_url=row["image_url"]
                ) for row in step_rows
            ],
        )


def update_recipe(
    recipe_id: int,
    title: str,
    category: RecipeCategory,
    cook_time: int,
    ingredients: list[Ingredient],
    steps: list[RecipeStep],
) -> bool:
    with connect_db() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE recipes
            SET title = ?, category = ?, cook_time = ?
            WHERE id = ?
            """,
            (
                title,
                category,
                cook_time,
                recipe_id,
            )
        )

        if cursor.rowcount == 0:
            return False

        cursor.execute(
            "DELETE FROM ingredients WHERE recipe_id = ?",
            (recipe_id,),
        )
        cursor.execute(
            "DELETE FROM recipe_steps WHERE recipe_id = ?",
            (recipe_id,),
        )

        for ingredient in ingredients:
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
                    ingredient.name,
                    ingredient.amount,
                    ingredient.unit,
                ),
            )

        for step_order, step in enumerate(steps, start=1):
            cursor.execute(
                """
                INSERT INTO recipe_steps (
                    recipe_id,
                    step_order,
                    desc,
                    image_url
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    recipe_id,
                    step_order,
                    step.desc,
                    step.image_url,
                ),
            )

        return True


def delete_recipe(recipe_id: int) -> bool:
    with connect_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM recipes WHERE id = ?",
            (recipe_id,),
        )
        return cursor.rowcount > 0