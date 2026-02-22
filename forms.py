from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, IntegerField, FloatField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Length, Email, EqualTo, NumberRange, ValidationError, Optional
from models import User
import re

# ==========================
# Форми для користувачів
# ==========================
class RegistrationForm(FlaskForm):
    username = StringField(
        "Ім'я користувача",
        validators=[
            DataRequired(message="Це поле обов'язкове"),
            Length(min=2, max=50, message="Ім'я повинно містити від 2 до 50 символів")
        ]
    )
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Це поле обов'язкове"),
            Email(message="Введіть коректну email адресу (наприклад: user@example.com)")
        ]
    )
    password = PasswordField(
        "Пароль",
        validators=[
            DataRequired(message="Це поле обов'язкове"),
            Length(min=6, message="Пароль повинен містити мінімум 6 символів")
        ]
    )
    confirm_password = PasswordField(
        "Підтвердіть пароль",
        validators=[
            DataRequired(message="Це поле обов'язкове"),
            EqualTo("password", message="Паролі не співпадають")
        ]
    )
    submit = SubmitField("Зареєструватися")

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("Це ім'я користувача вже зайняте. Оберіть інше.")

    def validate_email(self, email):
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email.data):
            raise ValidationError("Введіть коректну email адресу (наприклад: user@example.com)")
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("Цей email вже зареєстрований. Спробуйте увійти або використайте інший email.")


class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Це поле обов'язкове"),
            Email(message="Введіть коректну email адресу")
        ]
    )
    password = PasswordField(
        "Пароль",
        validators=[DataRequired(message="Це поле обов'язкове")]
    )
    remember = BooleanField("Запам'ятати мене")
    submit = SubmitField("Увійти")


class ProfileEditForm(FlaskForm):
    username = StringField(
        "Ім'я користувача",
        validators=[
            DataRequired(message="Це поле обов'язкове"),
            Length(min=2, max=50, message="Ім'я повинно містити від 2 до 50 символів")
        ]
    )
    bio = TextAreaField(
        "Про себе",
        validators=[Optional(), Length(max=300, message="Максимум 300 символів")]
    )
    avatar = StringField(
        "URL аватарки",
        validators=[Optional(), Length(max=300)]
    )
    submit = SubmitField("Зберегти зміни")

    def __init__(self, current_user_id, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.current_user_id = current_user_id

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user and user.id != self.current_user_id:
            raise ValidationError("Це ім'я вже зайняте. Оберіть інше.")


# ==========================
# Форми для страв
# ==========================
class DishForm(FlaskForm):
    name = StringField("Назва страви", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("Опис", validators=[DataRequired(), Length(max=500)])
    price = FloatField("Ціна (грн)", validators=[DataRequired(), NumberRange(min=0.01, message="Ціна повинна бути більше 0")])
    category = SelectField("Категорія", choices=[
        ("Закуски", "Закуски"),
        ("Салати", "Салати"),
        ("Супи", "Супи"),
        ("Основні страви", "Основні страви"),
        ("Десерти", "Десерти"),
        ("Напої", "Напої"),
        ("Інше", "Інше")
    ])
    image = StringField("URL зображення")
    submit = SubmitField("Зберегти")


# ==========================
# Форма для відгуків
# ==========================
class ReviewForm(FlaskForm):
    rating = SelectField("Оцінка", choices=[(str(i), f"{'⭐' * i}") for i in range(1, 6)], validators=[DataRequired()])
    text = TextAreaField("Ваш відгук", validators=[DataRequired(), Length(min=10, max=500)])
    submit = SubmitField("Додати відгук")


# ==========================
# Форма для замовлення
# ==========================
class OrderForm(FlaskForm):
    quantity = IntegerField("Кількість", validators=[DataRequired(), NumberRange(min=1, max=100)])
    submit = SubmitField("Додати до кошика")


# ==========================
# Форма бронювання столика
# ==========================
class ReservationForm(FlaskForm):
    date = StringField(
        "Дата",
        validators=[DataRequired(message="Оберіть дату")]
    )
    time = SelectField(
        "Час",
        choices=[
            ("10:00", "10:00"), ("10:30", "10:30"),
            ("11:00", "11:00"), ("11:30", "11:30"),
            ("12:00", "12:00"), ("12:30", "12:30"),
            ("13:00", "13:00"), ("13:30", "13:30"),
            ("14:00", "14:00"), ("14:30", "14:30"),
            ("15:00", "15:00"), ("15:30", "15:30"),
            ("16:00", "16:00"), ("16:30", "16:30"),
            ("17:00", "17:00"), ("17:30", "17:30"),
            ("18:00", "18:00"), ("18:30", "18:30"),
            ("19:00", "19:00"), ("19:30", "19:30"),
            ("20:00", "20:00"), ("20:30", "20:30"),
            ("21:00", "21:00"), ("21:30", "21:30"),
        ],
        validators=[DataRequired()]
    )
    guests = SelectField(
        "Кількість гостей",
        choices=[(str(i), f"{i} {'гість' if i == 1 else 'гості' if i in (2,3,4) else 'гостей'}") for i in range(1, 13)],
        validators=[DataRequired()]
    )
    comment = TextAreaField(
        "Побажання (необов'язково)",
        validators=[Optional(), Length(max=300)]
    )
    submit = SubmitField("Забронювати столик")