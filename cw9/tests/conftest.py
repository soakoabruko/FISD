import logging
import sqlite3

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from database import get_db, init_db


@pytest.fixture(scope="session")
def password_hash():
    return generate_password_hash("12345678")


@pytest.fixture
def app(tmp_path, password_hash):
    app = create_app({
        "DATABASE": tmp_path / "test.sqlite3",
        "SECRET_KEY": "only-for-local-tests",
        "TESTING": True,
        "MAX_CONTENT_LENGTH": 10 * 1024,
        "LOG_FILE": tmp_path / "test.log",
    })
    with app.app_context():
        init_db()
        connection = get_db()
        connection.executemany(
            """
                INSERT INTO users (
                    id,
                    username,
                    email,
                    password_hash
                ) VALUES (?, ?, ?, ?)
            """,
            (
                (1, "Виктория", "vmnurtdinova@kpfu.ru", password_hash),
                (2, "Soako", "soakoabruko@gmail.com", password_hash),
            ),
        )
        connection.executemany(
            """
                INSERT INTO recipes (
                    id,
                    user_id,
                    name,
                    category,
                    cook_time
                ) VALUES (?, ?, ?, ?, ?)
            """,
            (
                (
                    1,
                    1,
                    "Яйцо пашот в микроволновке",
                    "Завтрак",
                    3,
                ),
                (
                    2,
                    1,
                    "Овощной салат с зерненым творогом и песто",
                    "Обед",
                    5,
                ),
                (
                    3,
                    2,
                    "Говяжий язык с миксом из салатной зелени",
                    "Ужин",
                    5,
                ),
            ),
        )
        connection.executemany(
            """
                INSERT INTO ingredients (
                    recipe_id,
                    name,
                    amount,
                    unit
                ) VALUES (?, ?, ?, ?)
            """,
            (
                (1, "Куриное яйцо", 60, "г"),
                (1, "Вода", 100, "мл"),
                (2, "Помидор", 2, "шт"),
                (2, "Зерненый творог в сливках", 60, "г"),
                (2, "Соус песто", 15, "мл"),
                (2, "Кинза", 0.5, "шт"),
                (2, "Красный лук", 0.25, "шт"),
                (3, "Говяжий язык", 40, "г"),
                (3, "Салатная смесь", 40, "г"),
                (3, "Оливковое масло", 5, "мл"),
                (3, "Лимонный сок", 5, "мл"),
            ),
        )
        connection.executemany(
            """
                INSERT INTO steps (
                    recipe_id,
                    desc,
                    image_url
                ) VALUES (?, ?, ?)
            """,
            (
                (
                    1,
                    "Налейте холодную воду в небольшую кружку. Добавьте соль и перемешайте до растворения.",
                    "https://i.ibb.co/zq0cM0t/recipe-1-step-1.png",
                ),
                (
                    1,
                    "Аккуратно разбейте в кружку яйцо, чтобы не повредить желток. Поставьте емкость в микроволновку на максимальную мощность на 2 минуты.",
                    "https://i.ibb.co/SDFDvQvr/recipe-1-step-2.png",
                ),
                (
                    1,
                    "На тарелку выложите лист салата, а сверху положите готовое яйцо, приготовленное в микроволновке в кружке, пашот.",
                    "https://i.ibb.co/67bB38GS/recipe-1-step-3.png",
                ),
                (
                    2,
                    "Нарежьте помидоры на 6–8 частей, удалив плодоножку. Нарежьте лук тонкими кольцами, разделите их пальцами.",
                    "https://i.ibb.co/ZpGLmBPT/recipe-2-step-1.png",
                ),
                (
                    2,
                    "Смешайте в большой миске помидоры, лук и творог без сливок. Мелко порубите кинзу и добавьте в салат.",
                    "https://i.ibb.co/vvhpxJwb/recipe-2-step-2.png",
                ),
                (
                    2,
                    "Заправьте соусом песто и добавьте немного соли.",
                    "https://i.ibb.co/rGh4mMB5/recipe-2-step-3.png",
                ),
                (
                    3,
                    "Нарежьте отварной говяжий язык тонкими ломтиками. Выложите на тарелку.",
                    "https://i.ibb.co/ymm2TW8z/recipe-3-step-1.png",
                ),
                (
                    3,
                    "Выложите микс салатов в миску, посыпьте солью. Смешайте в небольшой пиале масло с лимонным соком и перцем.",
                    "https://i.ibb.co/twKbQ1J2/recipe-3-step-2.png",
                ),
                (
                    3,
                    "Полейте салатный микс заправкой. Перемешайте и положите на тарелку рядом с нарезанным языком.",
                    "https://i.ibb.co/DHtyLJSW/recipe-3-step-3.png",
                ),
            ),
        )
        connection.commit()

    yield app

    for handler in app.logger.handlers[:]:
        if isinstance(handler, logging.FileHandler):
            app.logger.removeHandler(handler)
            handler.close()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    connection = sqlite3.connect(app.config["DATABASE"])
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    yield connection
    connection.close()


@pytest.fixture
def csrf_headers():
    def headers_for(test_client):
        response = test_client.get("/login")
        return {"X-CSRF-Token": response.headers["X-CSRF-Token"]}

    return headers_for


@pytest.fixture
def authenticated_client(client, csrf_headers):
    response = client.post(
        "/login", data={"email": "vmnurtdinova@kpfu.ru", "password": "12345678"},
        headers=csrf_headers(client),
    )
    assert response.status_code == 302
    return client