from app import app, db
from sqlalchemy import text

def migrate():
    with app.app_context():
        with db.engine.connect() as conn:
            # --- Додаємо avatar якщо не існує ---
            try:
                conn.execute(text("ALTER TABLE \"user\" ADD COLUMN avatar VARCHAR(300)"))
                conn.commit()
                print("✅ Колонку 'avatar' додано")
            except Exception as e:
                conn.rollback()
                if "already exists" in str(e) or "вже існує" in str(e):
                    print("ℹ️  Колонка 'avatar' вже існує — пропускаємо")
                else:
                    print(f"⚠️  avatar: {e}")

            # --- Додаємо bio якщо не існує ---
            try:
                conn.execute(text("ALTER TABLE \"user\" ADD COLUMN bio VARCHAR(300)"))
                conn.commit()
                print("✅ Колонку 'bio' додано")
            except Exception as e:
                conn.rollback()
                if "already exists" in str(e) or "вже існує" in str(e):
                    print("ℹ️  Колонка 'bio' вже існує — пропускаємо")
                else:
                    print(f"⚠️  bio: {e}")

            # --- Створюємо таблицю reservation якщо не існує ---
            try:
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS reservation (
                        id SERIAL PRIMARY KEY,
                        user_id INTEGER NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
                        date VARCHAR(20) NOT NULL,
                        time VARCHAR(10) NOT NULL,
                        guests INTEGER NOT NULL DEFAULT 2,
                        comment VARCHAR(300),
                        status VARCHAR(30) DEFAULT 'Очікує',
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """))
                conn.commit()
                print("✅ Таблицю 'reservation' створено (або вже існувала)")
            except Exception as e:
                conn.rollback()
                print(f"⚠️  reservation: {e}")

        print("\n✅ Міграція завершена! Тепер запустіть: python init_db.py")

if __name__ == "__main__":
    migrate()