import sys

print("=" * 60)
print("Тестування підключення до PostgreSQL")
print("=" * 60)

# Крок 1: Перевірка psycopg2
print("\n1. Перевірка psycopg2...")
try:
    import psycopg2
    print("   ✅ psycopg2 встановлено")
    print(f"   Версія: {psycopg2.__version__}")
except ImportError as e:
    print(f"   ❌ Помилка: {e}")
    print("   Встановіть: pip install psycopg2-binary")
    sys.exit(1)

# Крок 2: Перевірка SQLAlchemy
print("\n2. Перевірка SQLAlchemy...")
try:
    import sqlalchemy
    print("   ✅ SQLAlchemy встановлено")
    print(f"   Версія: {sqlalchemy.__version__}")
except ImportError as e:
    print(f"   ❌ Помилка: {e}")
    print("   Встановіть: pip install Flask-SQLAlchemy")
    sys.exit(1)

# Крок 3: Читання конфігурації
print("\n3. Читання конфігурації...")
try:
    from config import Config
    db_url = Config.SQLALCHEMY_DATABASE_URI
    print(f"   ✅ Конфігурація завантажена")
    
    # Приховуємо пароль
    safe_url = db_url.split('@')[0].split(':')[0:2]
    safe_url = ':'.join(safe_url) + ':****@' + db_url.split('@')[1]
    print(f"   URL: {safe_url}")
except Exception as e:
    print(f"   ❌ Помилка: {e}")
    sys.exit(1)

# Крок 4: Тестування прямого підключення
print("\n4. Тестування прямого підключення через psycopg2...")
try:
    # Парсимо URL
    from urllib.parse import urlparse
    parsed = urlparse(db_url.split('?')[0])  # Видаляємо параметри запиту
    
    conn = psycopg2.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        user=parsed.username,
        password=parsed.password,
        database=parsed.path[1:]  # Видаляємо перший слеш
    )
    
    # Тестовий запит
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()
    cursor.close()
    conn.close()
    
    print("   ✅ Пряме підключення успішне!")
    print(f"   PostgreSQL: {version[0].split(',')[0]}")
    
except psycopg2.OperationalError as e:
    print(f"   ❌ Помилка підключення: {e}")
    print("\n   Можливі причини:")
    print("   - PostgreSQL не запущений")
    print("   - Невірний пароль у config.py")
    print("   - База даних не існує")
    print("\n   Рішення:")
    print("   1. Перевірте, чи запущений PostgreSQL")
    print("   2. Перевірте пароль у config.py")
    print("   3. Створіть базу: psql -U postgres -c \"CREATE DATABASE restaurant_db WITH ENCODING='UTF8';\"")
    sys.exit(1)
except UnicodeDecodeError as e:
    print(f"   ❌ Помилка кодування: {e}")
    print("\n   Рішення: Пересоздайте базу даних з UTF-8 кодуванням")
    print("   Дивіться файл FIX_ENCODING_ERROR.md")
    sys.exit(1)
except Exception as e:
    print(f"   ❌ Невідома помилка: {e}")
    sys.exit(1)

# Крок 5: Тестування через SQLAlchemy
print("\n5. Тестування через SQLAlchemy...")
try:
    from sqlalchemy import create_engine, text
    
    engine = create_engine(db_url)
    
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("   ✅ SQLAlchemy підключення успішне!")
        
except Exception as e:
    print(f"   ❌ Помилка: {e}")
    sys.exit(1)

# Крок 6: Перевірка існування таблиць
print("\n6. Перевірка таблиць у базі даних...")
try:
    from sqlalchemy import create_engine, inspect
    
    engine = create_engine(db_url)
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    if tables:
        print(f"   ✅ Знайдено {len(tables)} таблиць:")
        for table in tables:
            print(f"      - {table}")
    else:
        print("   ℹ️  Таблиці не знайдено (база порожня)")
        print("   Запустіть: python init_db.py")
        
except Exception as e:
    print(f"   ❌ Помилка: {e}")

# Підсумок
print("\n" + "=" * 60)
print("✅ ВСІ ПЕРЕВІРКИ ПРОЙДЕНО УСПІШНО!")
print("=" * 60)
print("\nМожете запускати додаток:")
print("  python init_db.py  # (якщо таблиць немає)")
print("  python app.py")
print("=" * 60)
