"""
Скрипт для ініціалізації бази даних з тестовими даними
"""
from app import app, db
from models import User, Dish
from werkzeug.security import generate_password_hash

def init_database():
    with app.app_context():
        # Створити таблиці
        print("Створення таблиць...")
        db.create_all()
        
        # Перевірити, чи вже є адміністратор
        admin = User.query.filter_by(is_admin=True).first()
        if not admin:
            print("Створення адміністратора...")
            admin = User(
                username="admin",
                email="admin@restaurant.com",
                password=generate_password_hash("admin123"),
                is_admin=True
            )
            db.session.add(admin)
        else:
            print("Адміністратор вже існує")
        
        # Перевірити, чи вже є страви
        if Dish.query.count() == 0:
            print("Додавання тестових страв...")
            
            dishes = [
                Dish(
                    name="Борщ український",
                    description="Традиційний червоний борщ зі свіжими овочами, м'ясом та сметаною",
                    price=85.00,
                    category="Супи",
                    image="https://images.unsplash.com/photo-1604908176997-125f25cc6f3d?w=400"
                ),
                Dish(
                    name="Вареники з картоплею",
                    description="Домашні вареники з картопляною начинкою та смаженою цибулею",
                    price=120.00,
                    category="Основні страви",
                    image="https://images.unsplash.com/photo-1626200419199-391ae4be7a41?w=400"
                ),
                Dish(
                    name="Салат Цезар",
                    description="Класичний салат з курячою грудкою, листям салату, пармезаном та соусом Цезар",
                    price=95.00,
                    category="Салати",
                    image="https://images.unsplash.com/photo-1546793665-c74683f339c1?w=400"
                ),
                Dish(
                    name="Деруни",
                    description="Картопляні деруни зі сметаною",
                    price=75.00,
                    category="Закуски",
                    image="https://images.unsplash.com/photo-1568744979854-caa4dc1ca51a?w=400"
                ),
                Dish(
                    name="Котлета по-київськи",
                    description="Соковита куряча котлета з вершковим маслом всередині",
                    price=180.00,
                    category="Основні страви",
                    image="https://images.unsplash.com/photo-1598103442097-8b74394b95c6?w=400"
                ),
                Dish(
                    name="Грецький салат",
                    description="Свіжі овочі, фета, маслини та оливкова олія",
                    price=90.00,
                    category="Салати",
                    image="https://images.unsplash.com/photo-1540189549336-e6e99c3679fe?w=400"
                ),
                Dish(
                    name="Наполеон",
                    description="Класичний торт Наполеон з заварним кремом",
                    price=65.00,
                    category="Десерти",
                    image="https://images.unsplash.com/photo-1464349095431-e9a21285b5f3?w=400"
                ),
                Dish(
                    name="Круасан",
                    description="Свіжий французький круасан з вершковим маслом",
                    price=45.00,
                    category="Десерти",
                    image="https://images.unsplash.com/photo-1555507036-ab1f4038808a?w=400"
                ),
                Dish(
                    name="Капучино",
                    description="Класичний італійський капучино з молочною пінкою",
                    price=55.00,
                    category="Напої",
                    image="https://images.unsplash.com/photo-1572442388796-11668a67e53d?w=400"
                ),
                Dish(
                    name="Свіжовичавлений сік",
                    description="Апельсиновий сік, свіжовичавлений",
                    price=60.00,
                    category="Напої",
                    image="https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=400"
                ),
                Dish(
                    name="Паста Карбонара",
                    description="Італійська паста з беконом, яйцями та пармезаном",
                    price=140.00,
                    category="Основні страви",
                    image="https://images.unsplash.com/photo-1612874742237-6526221588e3?w=400"
                ),
                Dish(
                    name="Суп гриб",
                    description="Крем-суп з лісових грибів зі вершками",
                    price=80.00,
                    category="Супи",
                    image="https://images.unsplash.com/photo-1547592166-23ac45744acd?w=400"
                ),
            ]
            
            for dish in dishes:
                db.session.add(dish)
            
        else:
            print("Страви вже існують")
        
        # Зберегти зміни
        db.session.commit()
        print("✅ База даних успішно ініціалізована!")
        print("\n📧 Дані для входу адміністратора:")
        print("   Email: admin@restaurant.com")
        print("   Пароль: admin123")
        print("\n⚠️  ВАЖЛИВО: Змініть пароль після першого входу!")

if __name__ == "__main__":
    init_database()