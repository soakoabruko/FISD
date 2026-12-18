class RecipeRepository:
    SORT_RULES = {
        "Новые": "r.id DESC",
        "Старые": "r.id ASC",
        "Быстрые": "r.cook_time ASC",
        "Долгие": "r.cook_time DESC",
    }

    RECIPE_QUERY = """
        SELECT
            r.id AS recipe_id,
            r.name,
            r.category,
            r.cook_time,
            u.id AS user_id,
            u.username
        FROM recipes r
        JOIN users u ON u.id = r.user_id
    """
    
    def __init__(self, connection):
        self.connection = connection

    def list(self, search_query="", category="Все", sort="Новые"):
        query = self.RECIPE_QUERY.replace("SELECT", "SELECT DISTINCT", 1)
        conditions = []
        parameters = []
        if search_query:
            query += """
                LEFT JOIN ingredients i ON r.id = i.recipe_id
                LEFT JOIN steps s ON r.id = s.recipe_id
            """
            conditions.append(
                "(instr(casefold(r.name), ?) > 0 OR instr(casefold(i.name), ?) > 0 OR instr(casefold(s.desc), ?) > 0)"
            )
            parameters.extend((search_query,) * 3)
        if category != "Все":
            conditions.append("category = ?")
            parameters.append(category)
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY " + self.SORT_RULES[sort]
        return self.connection.execute(query, parameters).fetchall()

    def get(self, recipe_id):
        return self.connection.execute(
            self.RECIPE_QUERY + " WHERE r.id = ?",
            (recipe_id,),
        ).fetchone()

    def ingredient_list(self, recipe_id):
        return self.connection.execute(
            """
                SELECT
                    i.name,
                    i.amount,
                    i.unit
                FROM ingredients i
                JOIN recipes r ON r.id = i.recipe_id
                WHERE r.id = ?
                ORDER BY i.name
            """,
            (recipe_id,),
        ).fetchall()

    def step_list(self, recipe_id):
        return self.connection.execute(
            """
                SELECT
                    s.desc,
                    s.image_url
                FROM steps s
                JOIN recipes r ON r.id = s.recipe_id
                WHERE r.id = ?
            """,
            (recipe_id,),
        ).fetchall()

    def _add_ingredient(self, recipe_id, name, amount, unit):
        cursor = self.connection.execute(
            """
                INSERT INTO ingredients (
                    recipe_id,
                    name,
                    amount,
                    unit
                ) VALUES (?, ?, ?, ?)
            """,
            (recipe_id, name, amount, unit),
        )
        return cursor.lastrowid

    def _add_step(self, recipe_id, desc, image_url):
        cursor = self.connection.execute(
            """
                INSERT INTO steps (
                    recipe_id,
                    desc,
                    image_url
                ) VALUES (?, ?, ?)
            """,
            (recipe_id, desc, image_url),
        )
        return cursor.lastrowid

    def add_recipe(
        self,
        user_id,
        recipe_name,
        category,
        cook_time,
        ingredients,
        steps,
    ):
        cursor = self.connection.execute(
            """
                INSERT INTO recipes (
                    user_id,
                    name,
                    category,
                    cook_time
                ) VALUES (?, ?, ?, ?)
            """,
            (user_id, recipe_name, category, cook_time)
        )
        recipe_id = cursor.lastrowid
        for ingredient_name, amount, unit in ingredients:
            self._add_ingredient(recipe_id, ingredient_name, amount, unit)
        for desc, image_url in steps:
            self._add_step(recipe_id, desc, image_url)
        return recipe_id

    def edit(
        self,
        recipe_id,
        recipe_name,
        category,
        cook_time,
        ingredients,
        steps,
    ):
        self.connection.execute(
            """
                UPDATE recipes
                SET
                    name = ?,
                    category = ?,
                    cook_time = ?
                WHERE id = ?
            """,
            (recipe_name, category, cook_time, recipe_id),
        )
        self.connection.execute(
            "DELETE FROM ingredients WHERE recipe_id = ?",
            (recipe_id,),
        )
        for ingredient_name, amount, unit in ingredients:
            self._add_ingredient(recipe_id, ingredient_name, amount, unit)
        self.connection.execute(
            "DELETE FROM steps WHERE recipe_id = ?",
            (recipe_id,),
        )
        for desc, image_url in steps:
            self._add_step(recipe_id, desc, image_url)

    def delete(self, recipe_id):
        self.connection.execute(
            "DELETE FROM recipes WHERE id = ?",
            (recipe_id,),
        )