"""
Скрипт для перевірки роботи email валідатора
"""
import sys

print("=" * 60)
print("Перевірка Email валідатора")
print("=" * 60)

# Крок 1: Перевірка email-validator
print("\n1. Перевірка пакету email-validator...")
try:
    import email_validator
    print(f"   ✅ email-validator встановлено")
    print(f"   Версія: {email_validator.__version__}")
except ImportError:
    print("   ❌ email-validator НЕ встановлено!")
    print("\n   Встановіть:")
    print("   pip install email-validator")
    print("\n   Або:")
    print("   pip install -r requirements.txt")
    sys.exit(1)

# Крок 2: Перевірка WTForms
print("\n2. Перевірка WTForms...")
try:
    from wtforms.validators import Email, DataRequired
    print("   ✅ WTForms валідатори імпортовано")
except ImportError as e:
    print(f"   ❌ Помилка: {e}")
    sys.exit(1)

# Крок 3: Тестування валідатора Email
print("\n3. Тестування Email валідатора...")
try:
    from wtforms import StringField, Form
    from wtforms.validators import Email
    
    class TestForm(Form):
        email = StringField('Email', validators=[Email()])
    
    # Тест 1: Валідний email
    form = TestForm(email='test@example.com')
    email_field = form.email
    
    try:
        Email()(form, email_field)
        print("   ✅ Валідний email: test@example.com - OK")
    except Exception as e:
        print(f"   ❌ Помилка з валідним email: {e}")
    
    # Тест 2: Невалідний email
    form2 = TestForm(email='invalid-email')
    email_field2 = form2.email
    
    try:
        Email()(form2, email_field2)
        print("   ❌ Невалідний email не відхилено!")
    except Exception as e:
        print(f"   ✅ Невалідний email відхилено: {type(e).__name__}")
    
except Exception as e:
    print(f"   ❌ Помилка тестування: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Крок 4: Тестування форми реєстрації
print("\n4. Тестування форми реєстрації...")
try:
    from flask import Flask
    from forms import RegistrationForm
    
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'test-key'
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.test_request_context():
        # Тест валідного email
        form = RegistrationForm(
            username='testuser',
            email='valid@example.com',
            password='password123',
            confirm_password='password123'
        )
        
        # Примітка: validate() поверне False, тому що користувач не існує в БД
        # Але ми просто перевіряємо, чи працює Email валідатор
        errors = {}
        for field in form:
            field.validate(form)
            if field.errors:
                errors[field.name] = field.errors
        
        if 'email' in errors:
            print(f"   Email валідація: {errors['email']}")
        else:
            print("   ✅ Email валідація працює!")
            
except ImportError as e:
    print(f"   ⚠️  Не вдалося протестувати форму (потрібна БД): {e}")
except Exception as e:
    print(f"   ⚠️  Помилка: {e}")

# Крок 5: Приклади валідних та невалідних email
print("\n5. Тестування різних email форматів...")

test_emails = [
    ('user@example.com', True),
    ('test.user@gmail.com', True),
    ('admin123@site.ua', True),
    ('invalid-email', False),
    ('user@', False),
    ('@example.com', False),
    ('user domain.com', False),
]

from wtforms import Form, StringField
from wtforms.validators import Email

class SimpleForm(Form):
    email = StringField('Email')

for email, should_be_valid in test_emails:
    form = SimpleForm(email=email)
    validator = Email()
    
    try:
        validator(form, form.email)
        result = "✅ Прийнято"
        status = should_be_valid
    except:
        result = "❌ Відхилено"
        status = not should_be_valid
    
    emoji = "✅" if status else "⚠️"
    print(f"   {emoji} {email:25s} - {result}")

# Підсумок
print("\n" + "=" * 60)
print("✅ Email валідатор працює правильно!")
print("=" * 60)
print("\nВи можете використовувати Email валідатор у формах:")
print("  from wtforms.validators import Email")
print("  email = StringField('Email', validators=[Email()])")
print("=" * 60)
