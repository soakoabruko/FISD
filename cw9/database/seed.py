from werkzeug.security import generate_password_hash

from . import get_db
from .recipes import RecipeRepository
from .users import UserRepository


DEMO_USERS = (
    ("Виктория", "vmnurtdinova@kpfu.ru", "12345678"),
)
DEMO_RECIPES = (
    (
        "vmnurtdinova@kpfu.ru",
        "Яйцо пашот в микроволновке",
        "Завтрак",
        "3",
        (
            ("Куриное яйцо", "60", "г"),
            ("Вода", "100", "мл"),
        ),
        (
            ("Налейте холодную воду в небольшую кружку. Добавьте соль и перемешайте до растворения.", "https://i.ibb.co/zq0cM0t/recipe-1-step-1.png"),
            ("Аккуратно разбейте в кружку яйцо, чтобы не повредить желток. Поставьте емкость в микроволновку на максимальную мощность на 2 минуты.", "https://i.ibb.co/SDFDvQvr/recipe-1-step-2.png"),
            ("На тарелку выложите лист салата, а сверху положите готовое яйцо, приготовленное в микроволновке в кружке, пашот.", "https://i.ibb.co/67bB38GS/recipe-1-step-3.png"),
        ),
    ),
    (
        "vmnurtdinova@kpfu.ru",
        "Овощной салат с зерненым творогом и песто",
        "Обед",
        "5",
        (
            ("Помидор", "2", "шт"),
            ("Зерненый творог в сливках", "60", "г"),
            ("Соус песто", "15", "мл"),
            ("Кинза", "0.5", "шт"),
            ("Красный лук", "0.25", "шт"),
        ),
        (
            ("Нарежьте помидоры на 6–8 частей, удалив плодоножку. Нарежьте лук тонкими кольцами, разделите их пальцами.", "https://i.ibb.co/ZpGLmBPT/recipe-2-step-1.png"),
            ("Смешайте в большой миске помидоры, лук и творог без сливок. Мелко порубите кинзу и добавьте в салат.", "https://i.ibb.co/vvhpxJwb/recipe-2-step-2.png"),
            ("Заправьте соусом песто и добавьте немного соли.", "https://i.ibb.co/rGh4mMB5/recipe-2-step-3.png"),
        ),
    ),
    (
        "vmnurtdinova@kpfu.ru",
        "Говяжий язык с миксом из салатной зелени",
        "Ужин",
        "5",
        (
            ("Говяжий язык", "40", "г"),
            ("Салатная смесь", "40", "г"),
            ("Оливковое масло", "5", "мл"),
            ("Лимонный сок", "5", "мл"),
        ),
        (
            ("Нарежьте отварной говяжий язык тонкими ломтиками. Выложите на тарелку.", "https://i.ibb.co/ymm2TW8z/recipe-3-step-1.png"),
            ("Выложите микс салатов в миску, посыпьте солью. Смешайте в небольшой пиале масло с лимонным соком и перцем.", "https://i.ibb.co/twKbQ1J2/recipe-3-step-2.png"),
            ("Полейте салатный микс заправкой. Перемешайте и положите на тарелку рядом с нарезанным языком.", "https://i.ibb.co/DHtyLJSW/recipe-3-step-3.png"),
        ),
    ),
)


def seed_db():
    with get_db() as db:
        user_repository = UserRepository(db)
        recipe_repository = RecipeRepository(db)

        for username, email, password in DEMO_USERS:
            if user_repository.get_by_email(email) is None:
                user_repository.create(
                    username,
                    email,
                    generate_password_hash(password),
                )

        for email, name, category, cook_time, ingredients, steps in DEMO_RECIPES:
            user_id = user_repository.get_by_email(email)["id"]
            recipe_repository.add_recipe(
                user_id,
                name,
                category,
                cook_time,
                ingredients,
                steps,
            )