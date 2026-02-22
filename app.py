from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import generate_csrf
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Dish, Order, OrderItem, Review, Reservation
from forms import RegistrationForm, LoginForm, DishForm, ReviewForm, OrderForm, ReservationForm, ProfileEditForm
from config import Config
from functools import wraps

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Будь ласка, увійдіть для доступу до цієї сторінки."
login_manager.login_message_category = "info"

# ==========================
# Context Processor
# ==========================
@app.context_processor
def inject_csrf_token():
    cart_count = 0
    if current_user.is_authenticated:
        cart = session.get('cart', {})
        cart_count = sum(cart.values())
    return dict(csrf_token=generate_csrf, cart_count=cart_count)

# ==========================
# Декоратор адміністратора
# ==========================
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("У вас немає доступу до цієї сторінки.", "danger")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return decorated_function

# ==========================
# Завантаження користувача
# ==========================
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==========================
# Головна сторінка
# ==========================
@app.route("/")
def index():
    category = request.args.get("category", "")
    search = request.args.get("search", "")

    query = Dish.query
    if category:
        query = query.filter(Dish.category == category)
    if search:
        query = query.filter(Dish.name.ilike(f"%{search}%"))

    dishes = query.all()
    categories = [cat[0] for cat in db.session.query(Dish.category).distinct().all() if cat[0]]

    return render_template(
        "index.html",
        dishes=dishes,
        categories=categories,
        selected_category=category,
        search=search
    )

# ==========================
# Окрема сторінка меню з фільтрацією
# ==========================
@app.route("/menu")
def menu():
    category = request.args.get("category", "")
    search = request.args.get("search", "")

    query = Dish.query
    if category:
        query = query.filter(Dish.category == category)
    if search:
        query = query.filter(Dish.name.ilike(f"%{search}%"))

    dishes = query.all()
    categories = [cat[0] for cat in db.session.query(Dish.category).distinct().all() if cat[0]]

    return render_template(
        "menu.html",
        dishes=dishes,
        categories=categories,
        selected_category=category,
        search=search
    )

# ==========================
# Сторінка страви
# ==========================
@app.route("/dish/<int:dish_id>")
def dish_detail(dish_id):
    dish = Dish.query.get_or_404(dish_id)
    reviews = Review.query.filter_by(dish_id=dish_id).order_by(Review.created_at.desc()).all()
    avg_rating = 0
    if reviews:
        avg_rating = sum(r.rating for r in reviews) / len(reviews)
    return render_template("dish_detail.html", dish=dish, reviews=reviews, avg_rating=avg_rating)

# ==========================
# Додати відгук
# ==========================
@app.route("/dish/<int:dish_id>/review", methods=["GET", "POST"])
@login_required
def add_review(dish_id):
    dish = Dish.query.get_or_404(dish_id)
    form = ReviewForm()
    existing_review = Review.query.filter_by(user_id=current_user.id, dish_id=dish_id).first()
    if existing_review:
        flash("Ви вже залишили відгук для цієї страви.", "warning")
        return redirect(url_for("dish_detail", dish_id=dish_id))
    if form.validate_on_submit():
        review = Review(
            user_id=current_user.id,
            dish_id=dish_id,
            rating=int(form.rating.data),
            text=form.text.data
        )
        db.session.add(review)
        db.session.commit()
        flash("Відгук додано!", "success")
        return redirect(url_for("dish_detail", dish_id=dish_id))
    return render_template("add_review.html", form=form, dish=dish)

# ==========================
# Профіль користувача
# ==========================
@app.route("/profile")
@login_required
def profile():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    reviews = Review.query.filter_by(user_id=current_user.id).order_by(Review.created_at.desc()).all()
    reservations = Reservation.query.filter_by(user_id=current_user.id).order_by(Reservation.created_at.desc()).all()
    total_spent = sum(o.total_price for o in orders)
    return render_template(
        "profile.html",
        orders=orders,
        reviews=reviews,
        reservations=reservations,
        total_spent=total_spent
    )

# ==========================
# Редагування профілю
# ==========================
@app.route("/profile/edit", methods=["GET", "POST"])
@login_required
def profile_edit():
    form = ProfileEditForm(current_user_id=current_user.id)
    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.bio = form.bio.data
        if form.avatar.data:
            current_user.avatar = form.avatar.data
        db.session.commit()
        flash("Профіль оновлено!", "success")
        return redirect(url_for("profile"))
    elif request.method == "GET":
        form.username.data = current_user.username
        form.bio.data = current_user.bio
        form.avatar.data = current_user.avatar
    return render_template("profile_edit.html", form=form)

# ==========================
# Бронювання столика
# ==========================
@app.route("/reservation", methods=["GET", "POST"])
@login_required
def reservation():
    form = ReservationForm()
    if form.validate_on_submit():
        new_reservation = Reservation(
            user_id=current_user.id,
            date=form.date.data,
            time=form.time.data,
            guests=int(form.guests.data),
            comment=form.comment.data,
            status="Очікує"
        )
        db.session.add(new_reservation)
        db.session.commit()
        flash(f"Столик заброньовано на {form.date.data} о {form.time.data}! Очікуйте підтвердження.", "success")
        return redirect(url_for("profile"))
    return render_template("reservation.html", form=form)

# ==========================
# Скасування бронювання
# ==========================
@app.route("/reservation/<int:reservation_id>/cancel", methods=["POST"])
@login_required
def cancel_reservation(reservation_id):
    res = Reservation.query.get_or_404(reservation_id)
    if res.user_id != current_user.id and not current_user.is_admin:
        flash("Немає доступу.", "danger")
        return redirect(url_for("profile"))
    res.status = "Скасовано"
    db.session.commit()
    flash("Бронювання скасовано.", "info")
    return redirect(url_for("profile"))

# ==========================
# Кошик
# ==========================
@app.route("/cart")
@login_required
def cart():
    cart = session.get('cart', {})
    cart_items = []
    total = 0
    for dish_id, quantity in cart.items():
        dish = Dish.query.get(int(dish_id))
        if dish:
            subtotal = dish.price * quantity
            cart_items.append({'dish': dish, 'quantity': quantity, 'subtotal': subtotal})
            total += subtotal
    return render_template("cart.html", cart_items=cart_items, total=total)

# ==========================
# Додати до кошика
# ==========================
@app.route("/add_to_cart/<int:dish_id>", methods=["POST"])
@login_required
def add_to_cart(dish_id):
    dish = Dish.query.get_or_404(dish_id)
    quantity = int(request.form.get('quantity', 1))
    cart = session.get('cart', {})
    dish_id_str = str(dish_id)
    cart[dish_id_str] = cart.get(dish_id_str, 0) + quantity
    session['cart'] = cart
    flash(f"'{dish.name}' додано до кошика!", "success")
    # Повертаємо на попередню сторінку
    return redirect(request.referrer or url_for("index"))

# ==========================
# Видалити з кошика
# ==========================
@app.route("/remove_from_cart/<int:dish_id>")
@login_required
def remove_from_cart(dish_id):
    cart = session.get('cart', {})
    dish_id_str = str(dish_id)
    if dish_id_str in cart:
        del cart[dish_id_str]
        session['cart'] = cart
        flash("Товар видалено з кошика.", "info")
    return redirect(url_for("cart"))

# ==========================
# Оформлення замовлення
# ==========================
@app.route("/checkout", methods=["POST"])
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash("Ваш кошик порожній!", "warning")
        return redirect(url_for("cart"))
    order = Order(user_id=current_user.id, status="Очікує")
    db.session.add(order)
    db.session.flush()
    total = 0
    for dish_id, quantity in cart.items():
        dish = Dish.query.get(int(dish_id))
        if dish:
            order_item = OrderItem(order_id=order.id, dish_id=dish.id, quantity=quantity, price=dish.price)
            db.session.add(order_item)
            total += dish.price * quantity
    order.total_price = total
    db.session.commit()
    session['cart'] = {}
    flash(f"Замовлення #{order.id} оформлено успішно! Загальна сума: {total:.2f} грн", "success")
    return redirect(url_for("my_orders"))

# ==========================
# Мої замовлення
# ==========================
@app.route("/my_orders")
@login_required
def my_orders():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("my_orders.html", orders=orders)

# ==========================
# Реєстрація
# ==========================
@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        user = User(username=form.username.data, email=form.email.data, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash("Обліковий запис створено! Тепер ви можете увійти.", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)

# ==========================
# Логін
# ==========================
@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            flash(f"Вітаємо, {user.username}!", "success")
            return redirect(next_page) if next_page else redirect(url_for("index"))
        flash("Невірний email або пароль.", "danger")
    return render_template("login.html", form=form)

# ==========================
# Вихід
# ==========================
@app.route("/logout")
@login_required
def logout():
    logout_user()
    session.pop('cart', None)
    flash("Ви вийшли з облікового запису.", "info")
    return redirect(url_for("index"))

# ==========================
# Адмін-панель
# ==========================
@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    users = User.query.all()
    dishes = Dish.query.all()
    orders = Order.query.order_by(Order.created_at.desc()).all()
    reservations = Reservation.query.order_by(Reservation.created_at.desc()).all()
    total_users = len(users)
    total_dishes = len(dishes)
    total_orders = len(orders)
    total_revenue = sum(order.total_price for order in orders)
    return render_template(
        "admin_dashboard.html",
        users=users, dishes=dishes, orders=orders, reservations=reservations,
        total_users=total_users, total_dishes=total_dishes,
        total_orders=total_orders, total_revenue=total_revenue
    )

# ==========================
# Підтвердження бронювання (адмін)
# ==========================
@app.route("/admin/reservation/<int:reservation_id>/update", methods=["POST"])
@login_required
@admin_required
def update_reservation_status(reservation_id):
    res = Reservation.query.get_or_404(reservation_id)
    new_status = request.form.get('status')
    if new_status in ["Очікує", "Підтверджено", "Скасовано"]:
        res.status = new_status
        db.session.commit()
        flash(f"Статус бронювання #{res.id} змінено на '{new_status}'.", "success")
    return redirect(url_for("admin_dashboard"))

# ==========================
# Додавання страви (адмін)
# ==========================
@app.route("/admin/dish/new", methods=["GET", "POST"])
@login_required
@admin_required
def new_dish():
    form = DishForm()
    if form.validate_on_submit():
        dish = Dish(
            name=form.name.data, description=form.description.data,
            price=form.price.data, category=form.category.data,
            image=form.image.data or "https://via.placeholder.com/300x200"
        )
        db.session.add(dish)
        db.session.commit()
        flash(f"Страва '{dish.name}' додана!", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("dish_form.html", form=form, title="Додати страву")

# ==========================
# Редагування страви (адмін)
# ==========================
@app.route("/admin/dish/<int:dish_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_dish(dish_id):
    dish = Dish.query.get_or_404(dish_id)
    form = DishForm()
    if form.validate_on_submit():
        dish.name = form.name.data
        dish.description = form.description.data
        dish.price = form.price.data
        dish.category = form.category.data
        dish.image = form.image.data or dish.image
        db.session.commit()
        flash(f"Страва '{dish.name}' оновлена!", "success")
        return redirect(url_for("admin_dashboard"))
    elif request.method == "GET":
        form.name.data = dish.name
        form.description.data = dish.description
        form.price.data = dish.price
        form.category.data = dish.category
        form.image.data = dish.image
    return render_template("dish_form.html", form=form, title="Редагувати страву")

# ==========================
# Видалення страви (адмін)
# ==========================
@app.route("/admin/dish/<int:dish_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_dish(dish_id):
    dish = Dish.query.get_or_404(dish_id)
    db.session.delete(dish)
    db.session.commit()
    flash(f"Страва '{dish.name}' видалена!", "success")
    return redirect(url_for("admin_dashboard"))

# ==========================
# Оновлення статусу замовлення (адмін)
# ==========================
@app.route("/admin/order/<int:order_id>/update_status", methods=["POST"])
@login_required
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    if new_status in ["Очікує", "Готується", "Готове", "Доставляється", "Завершено", "Скасовано"]:
        order.status = new_status
        db.session.commit()
        flash(f"Статус замовлення #{order.id} оновлено на '{new_status}'.", "success")
    else:
        flash("Невірний статус.", "danger")
    return redirect(url_for("admin_dashboard"))

# ==========================
# Створення першого адміністратора
# ==========================
@app.route("/create_admin")
def create_admin():
    admin = User.query.filter_by(is_admin=True).first()
    if admin:
        flash("Адміністратор вже існує!", "warning")
        return redirect(url_for("index"))
    hashed_pw = generate_password_hash("admin123")
    admin_user = User(username="admin", email="admin@restaurant.com", password=hashed_pw, is_admin=True)
    db.session.add(admin_user)
    db.session.commit()
    flash("Адміністратор створений! Email: admin@restaurant.com, Пароль: admin123", "success")
    return redirect(url_for("login"))

# ==========================
# Обробка помилок
# ==========================
@app.errorhandler(404)
def not_found_error(error):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template("500.html"), 500

# ==========================
# Ініціалізація бази
# ==========================
with app.app_context():
    db.create_all()
    print("База даних ініціалізована!")

if __name__ == "__main__":
    app.run(debug=True)