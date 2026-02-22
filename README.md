# Веб-додаток "Ресторан" на Flask

Повноцінний веб-сайт ресторану з системою замовлень, відгуків та адміністративною панеллю.

## Функціонал

### Для користувачів:
- ✅ Реєстрація та авторизація
- ✅ Перегляд меню страв з категоріями
- ✅ Детальна інформація про страви
- ✅ Система відгуків та оцінок
- ✅ Кошик для замовлень
- ✅ Історія замовлень
- ✅ Відстеження статусу замовлення

### Для адміністраторів:
- ✅ Адмін-панель з статистикою
- ✅ Управління стравами (додавання, редагування, видалення)
- ✅ Управління замовленнями (зміна статусу)
- ✅ Перегляд списку користувачів
- ✅ Статистика доходів та замовлень

### Безпека:
- ✅ CSRF захист для всіх форм
- ✅ Хешування паролів (bcrypt)
- ✅ Захист маршрутів (login_required, admin_required)
- ✅ Безпечні cookies
- ✅ Валідація форм
- ✅ SQL injection захист (ORM)
- ✅ XSS захист (автоматичне екранування в шаблонах)

## Встановлення

### 1. Встановіть PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

**Windows:**
Завантажте з https://www.postgresql.org/download/windows/

**macOS:**
```bash
brew install postgresql
```

### 2. Створіть базу даних

```bash
# Увійдіть в PostgreSQL
sudo -u postgres psql

# Створіть базу даних
CREATE DATABASE restaurant_db;

# Створіть користувача (опціонально)
CREATE USER restaurant_user WITH PASSWORD 'your_password';

# Надайте права
GRANT ALL PRIVILEGES ON DATABASE restaurant_db TO restaurant_user;

# Вийдіть
\q
```

### 3. Налаштуйте змінні середовища (опціонально)

Створіть файл `.env`:
```
SECRET_KEY=ваш-секретний-ключ-тут
DATABASE_URL=postgresql://postgres:password@localhost/restaurant_db
```

### 4. Встановіть залежності

```bash
# Створіть віртуальне середовище (рекомендовано)
python -m venv venv

# Активуйте його
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Встановіть залежності
pip install -r requirements.txt
```

### 5. Запустіть додаток

```bash
python app.py
```

Додаток буде доступний за адресою: http://127.0.0.1:5000

## Перший запуск

### Створення адміністратора

Після першого запуску перейдіть за адресою:
```
http://127.0.0.1:5000/create_admin
```

Це створить адміністратора з наступними даними:
- **Email:** admin@restaurant.com
- **Пароль:** admin123

⚠️ **ВАЖЛИВО:** Змініть пароль адміністратора після першого входу!

### Додавання страв

1. Увійдіть як адміністратор
2. Перейдіть в "Адмін-панель"
3. Натисніть "Додати страву"
4. Заповніть форму та збережіть

## Структура проекту

```
restaurant_app/
├── app.py                  # Головний файл додатку
├── config.py              # Конфігурація
├── models.py              # Моделі бази даних
├── forms.py               # Форми WTForms
├── requirements.txt       # Залежності
├── templates/            # HTML шаблони
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dish_detail.html
│   ├── add_review.html
│   ├── cart.html
│   ├── my_orders.html
│   ├── admin_dashboard.html
│   ├── dish_form.html
│   ├── 404.html
│   └── 500.html
└── static/               # Статичні файли
    └── css/
        └── style.css
```

## Моделі бази даних

### User (Користувач)
- id, username, email, password
- is_admin (чи є адміністратором)
- created_at (дата реєстрації)

### Dish (Страва)
- id, name, description
- price, category, image

### Order (Замовлення)
- id, user_id, status
- total_price, created_at

### OrderItem (Позиція замовлення)
- id, order_id, dish_id
- quantity, price

### Review (Відгук)
- id, user_id, dish_id
- rating (1-5), text, created_at

## Статуси замовлень

- **Очікує** - нове замовлення
- **Готується** - замовлення в процесі приготування
- **Готове** - замовлення готове
- **Доставляється** - замовлення доставляється
- **Завершено** - замовлення виконано
- **Скасовано** - замовлення скасовано

## Налаштування для production

1. **Змініть SECRET_KEY:**
   ```python
   # config.py
   SECRET_KEY = "складний-випадковий-ключ"
   ```

2. **Увімкніть HTTPS:**
   ```python
   # config.py
   SESSION_COOKIE_SECURE = True
   ```

3. **Вимкніть debug режим:**
   ```python
   # app.py
   app.run(debug=False)
   ```

4. **Використовуйте production WSGI сервер:**
   ```bash
   pip install gunicorn
   gunicorn app:app
   ```

## Тестування

### Тестові дані

Створіть кілька страв через адмін-панель:
- Назва: "Борщ", Категорія: "Супи", Ціна: 85
- Назва: "Вареники", Категорія: "Основні страви", Ціна: 120
- Назва: "Салат Цезар", Категорія: "Салати", Ціна: 95

### Тестовий сценарій

1. Зареєструйте нового користувача
2. Перегляньте меню
3. Додайте страви до кошика
4. Оформіть замовлення
5. Залиште відгук на страву
6. Увійдіть як адміністратор
7. Змініть статус замовлення

## Можливі проблеми

### Помилка підключення до БД
```
sqlalchemy.exc.OperationalError: could not connect to server
```
**Рішення:** Перевірте, чи запущений PostgreSQL та чи правильні дані підключення.

### Помилка CSRF
```
The CSRF token is missing
```
**Рішення:** Переконайтесь, що в формах є `{{ form.hidden_tag() }}` або `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}"/>`.

### ImportError
```
ModuleNotFoundError: No module named 'flask'
```
**Рішення:** Встановіть залежності: `pip install -r requirements.txt`

## Ліцензія

Цей проект створено для навчальних цілей.

## Автор

Flask Restaurant Web Application - 2024