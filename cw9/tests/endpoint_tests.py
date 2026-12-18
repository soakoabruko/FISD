def test_get_index_success(client):
    response = client.get("/")
    assert response.status_code == 200


def test_get_recipe_not_found(client):
    response = client.get("/recipe/4")
    assert response.status_code == 404


def test_add_recipe_success(authenticated_client, csrf_headers, db):
    data = {
        "recipe_name": "Маршмеллоу на костре",
        "category": "Десерт",
        "cook_time": "2",
        "ingredient_name": ["Маршмеллоу"],
        "amount": ["400"],
        "unit": ["г"],
        "desc": [
            "Подготовьте деревянные шпажки для жарки зефира.",
            "Пожарьте маршмеллоу. Проткните зефир шпажкой. Держите над огнем или горячими углями 1 минуту. Постоянно поворачивайте, чтобы зефир прожарился равномерно.",
            "Горячий зефир подавайте с горячим чаем.",
        ],
        "image_url": [
            "https://allwebs.ru/images/2026/12/18/recipe-4-step-1206869e34ea6915d.png",
            "https://allwebs.ru/images/2026/12/18/recipe-4-step-2e65d5083e77ca8ad.png",
            "https://allwebs.ru/images/2026/12/18/recipe-4-step-3dba3f5b5ad54fc9d.png",
        ],
    }
    response = authenticated_client.post(
        "/recipe/add",
        data=data,
        headers=csrf_headers(authenticated_client),
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/recipe/4")

    recipe = db.execute("SELECT * FROM recipes WHERE id = 4").fetchone()
    assert recipe is not None
    assert recipe["user_id"] == 1
    assert recipe["name"] == "Маршмеллоу на костре"
    assert recipe["category"] == "Десерт"
    assert recipe["cook_time"] == 2

    ingredients = db.execute(
        "SELECT * FROM ingredients WHERE recipe_id = 4"
    ).fetchall()
    assert len(ingredients) == 1
    assert ingredients[0]["name"] == "Маршмеллоу"
    assert ingredients[0]["amount"] == 400
    assert ingredients[0]["unit"] == "г"

    steps = db.execute(
        "SELECT desc, image_url FROM steps WHERE recipe_id = 4"
    ).fetchall()
    assert tuple(tuple(row) for row in steps) == tuple(
        zip(data["desc"], data["image_url"])
    )


def test_add_recipe_fail(authenticated_client, csrf_headers, db):
    data = {
        "recipe_name": "",
        "category": "",
        "cook_time": "",
    }
    response = authenticated_client.post(
        "/recipe/add",
        data=data,
        headers=csrf_headers(authenticated_client),
        follow_redirects=False,
    )
    assert response.status_code == 400
    assert not db.execute("SELECT * FROM recipes WHERE id = 4").fetchone()


def test_auth_success(client, csrf_headers):
    data = {
        "email": "vmnurtdinova@kpfu.ru",
        "password": "12345678",
    }
    response = client.post(
        "/login",
        data=data,
        headers=csrf_headers(client),
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    with client.session_transaction() as session:
        assert session.get("user_id") == 1


def test_add_recipe_unauthorized(client, csrf_headers, db):
    data = {
        "recipe_name": "Маршмеллоу на костре",
        "category": "Десерт",
        "cook_time": "2",
        "ingredient_name": ["Маршмеллоу"],
        "amount": ["400"],
        "unit": ["г"],
        "desc": [
            "Подготовьте деревянные шпажки для жарки зефира.",
            "Пожарьте маршмеллоу. Проткните зефир шпажкой. Держите над огнем или горячими углями 1 минуту. Постоянно поворачивайте, чтобы зефир прожарился равномерно.",
            "Горячий зефир подавайте с горячим чаем.",
        ],
        "image_url": [
            "https://allwebs.ru/images/2026/12/18/recipe-4-step-1206869e34ea6915d.png",
            "https://allwebs.ru/images/2026/12/18/recipe-4-step-2e65d5083e77ca8ad.png",
            "https://allwebs.ru/images/2026/12/18/recipe-4-step-3dba3f5b5ad54fc9d.png",
        ],
    }
    response = client.post(
        "/recipe/add",
        data=data,
        headers=csrf_headers(client),
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

    recipe = db.execute("SELECT * FROM recipes WHERE id = 4").fetchone()
    assert not recipe

    ingredients = db.execute(
        "SELECT * FROM ingredients WHERE recipe_id = 4"
    ).fetchall()
    assert not ingredients

    steps = db.execute(
        "SELECT desc, image_url FROM steps WHERE recipe_id = 4"
    ).fetchall()
    assert not steps


def test_remove_recipe_success(authenticated_client, csrf_headers, db):
    response = authenticated_client.post(
        "/recipe/remove/1",
        headers=csrf_headers(authenticated_client),
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert not db.execute("SELECT * FROM recipes WHERE id = 1").fetchone()


def test_remove_recipe_forbidden(authenticated_client, csrf_headers, db):
    response = authenticated_client.post(
        "/recipe/remove/3",
        headers=csrf_headers(authenticated_client),
        follow_redirects=False,
    )
    assert response.status_code == 403
    assert db.execute("SELECT * FROM recipes WHERE id = 3").fetchone()


def test_csrf_missing_token_on_login(client):
    data = {
        "email": "vmnurtdinova@kpfu.ru",
        "password": "12345678",
    }
    response = client.post(
        "/login",
        data=data,
    )
    assert response.status_code == 400
    
    with client.session_transaction() as session:
        assert "user_id" not in session