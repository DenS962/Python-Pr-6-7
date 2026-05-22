
# ============================================================
# Маршрутизація Flask: GET, POST, динамічні параметри
# ============================================================

from flask import Flask, request, render_template_string, redirect, url_for, jsonify, make_response, session, flash, abort
from functools import wraps
from datetime import datetime
import time


# ============================================================
# ЗАВДАННЯ 1.1
# ============================================================

app_1_1 = Flask(__name__)
app_1_1.secret_key = "secret-key-for-task-1-1"

BASE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
</head>
<body>
    <h1>{{ title }}</h1>
    <nav>
        <a href="{{ url_for('index') }}">Головна</a> |
        <a href="{{ url_for('post_list') }}">Публікації</a> |
        <a href="{{ url_for('search') }}">Пошук</a> |
        <a href="{{ url_for('post_create') }}">Створити публікацію</a>
    </nav>
    <hr>
    {{ content | safe }}
</body>
</html>
"""

posts_db_1_1 = [
    {"id": 1, "title": "Вступ до Python", "content": "Python - потужна мова програмування.", "author": "Іван"},
    {"id": 2, "title": "Flask для початківців", "content": "Flask - мікрофреймворк для Python.", "author": "Марія"},
    {"id": 3, "title": "REST API", "content": "REST - архітектурний стиль для API.", "author": "Петро"},
]
next_id_1_1 = 4


@app_1_1.route("/")
def index():
    content = """
    <p>Це головна сторінка веб-додатка.</p>
    <p>У цьому завданні реалізовано маршрутизацію, GET і POST запити.</p>
    """
    return render_template_string(BASE_TEMPLATE, title="Головна сторінка", content=content)


@app_1_1.route("/posts")
def post_list():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))

    start = (page - 1) * per_page
    end = start + per_page
    posts = posts_db_1_1[start:end]

    content = f"<p>Сторінка: {page}, записів на сторінці: {per_page}</p>"

    for post in posts:
        content += f"""
        <article>
            <h2><a href="{url_for('post_detail', post_id=post['id'])}">{post['title']}</a></h2>
            <p>{post['content']}</p>
            <small>Автор: {post['author']}</small>
        </article>
        <hr>
        """

    return render_template_string(BASE_TEMPLATE, title="Список публікацій", content=content)


@app_1_1.route("/posts/<int:post_id>")
def post_detail(post_id):
    post = next((p for p in posts_db_1_1 if p["id"] == post_id), None)

    if post is None:
        return render_template_string(
            BASE_TEMPLATE,
            title="Помилка 404",
            content="<p>Публікацію не знайдено.</p>"
        ), 404

    content = f"""
    <h2>{post['title']}</h2>
    <p>{post['content']}</p>
    <p><strong>Автор:</strong> {post['author']}</p>
    """

    return render_template_string(BASE_TEMPLATE, title="Деталі публікації", content=content)


@app_1_1.route("/posts/create", methods=["GET", "POST"])
def post_create():
    global next_id_1_1

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        author = request.form.get("author", "").strip()

        if not title or not content or not author:
            error = "<p style='color:red;'>Усі поля обов'язкові.</p>"
            return render_template_string(BASE_TEMPLATE, title="Помилка", content=error)

        new_post = {
            "id": next_id_1_1,
            "title": title,
            "content": content,
            "author": author,
        }

        posts_db_1_1.append(new_post)
        next_id_1_1 += 1

        return redirect(url_for("post_detail", post_id=new_post["id"]))

    form = """
    <form method="POST">
        <label>Заголовок:</label><br>
        <input type="text" name="title"><br><br>

        <label>Автор:</label><br>
        <input type="text" name="author"><br><br>

        <label>Зміст:</label><br>
        <textarea name="content"></textarea><br><br>

        <button type="submit">Створити</button>
    </form>
    """

    return render_template_string(BASE_TEMPLATE, title="Створення публікації", content=form)


@app_1_1.route("/search")
def search():
    query = request.args.get("q", "").strip().lower()

    if not query:
        content = """
        <form method="GET">
            <input type="text" name="q" placeholder="Введіть запит">
            <button type="submit">Пошук</button>
        </form>
        """
    else:
        results = [
            post for post in posts_db_1_1
            if query in post["title"].lower() or query in post["content"].lower()
        ]

        content = f"<p>Результати пошуку для: <strong>{query}</strong></p>"

        if results:
            for post in results:
                content += f"<p><a href='{url_for('post_detail', post_id=post['id'])}'>{post['title']}</a></p>"
        else:
            content += "<p>Нічого не знайдено.</p>"

    return render_template_string(BASE_TEMPLATE, title="Пошук", content=content)


@app_1_1.route("/archive/<int:year>/<int:month>")
def archive(year, month):
    content = f"<p>Архів публікацій за {month:02d}.{year}</p>"
    return render_template_string(BASE_TEMPLATE, title="Архів", content=content)


@app_1_1.route("/user/<string:username>")
def user_profile(username):
    content = f"<p>Профіль користувача: <strong>{username}</strong></p>"
    return render_template_string(BASE_TEMPLATE, title="Профіль користувача", content=content)


# ============================================================
# ЗАВДАННЯ 1.2
# Views/контролери для обробки запитів у Flask
# ============================================================

app_1_2 = Flask(__name__)

items_db = {
    1: {"id": 1, "name": "Ноутбук", "price": 25000, "category": "електроніка"},
    2: {"id": 2, "name": "Книга Python", "price": 500, "category": "книги"},
    3: {"id": 3, "name": "Навушники", "price": 2000, "category": "електроніка"},
}
next_item_id = 4


def validate_json(required_fields):
    """Декоратор для перевірки JSON-запитів."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            data = request.get_json(silent=True)

            if data is None:
                return jsonify({"error": "Очікується JSON"}), 400

            missing = [field for field in required_fields if field not in data]

            if missing:
                return jsonify({"error": f"Відсутні поля: {', '.join(missing)}"}), 400

            return f(*args, **kwargs)
        return wrapper
    return decorator


@app_1_2.route("/api/items", methods=["GET"])
def get_items():
    category = request.args.get("category")
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    sort = request.args.get("sort", "id")
    order = request.args.get("order", "asc")

    items = list(items_db.values())

    if category:
        items = [item for item in items if item["category"] == category]

    if min_price is not None:
        items = [item for item in items if item["price"] >= min_price]

    if max_price is not None:
        items = [item for item in items if item["price"] <= max_price]

    if sort in ["id", "name", "price", "category"]:
        reverse = order == "desc"
        items = sorted(items, key=lambda item: item[sort], reverse=reverse)

    return jsonify({
        "count": len(items),
        "items": items,
        "filters": {
            "category": category,
            "min_price": min_price,
            "max_price": max_price,
            "sort": sort,
            "order": order,
        }
    })


@app_1_2.route("/api/items", methods=["POST"])
@validate_json(["name", "price", "category"])
def create_item():
    global next_item_id

    data = request.get_json()

    name = str(data["name"]).strip()
    price = float(data["price"])
    category = str(data["category"]).strip()

    if not name:
        return jsonify({"error": "Назва не може бути порожньою"}), 400

    if price <= 0:
        return jsonify({"error": "Ціна має бути більшою за 0"}), 400

    item = {
        "id": next_item_id,
        "name": name,
        "price": price,
        "category": category,
    }

    items_db[next_item_id] = item
    next_item_id += 1

    return jsonify(item), 201


@app_1_2.route("/api/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    item = items_db.get(item_id)

    if item is None:
        return jsonify({"error": "Елемент не знайдено"}), 404

    return jsonify(item)


@app_1_2.route("/api/items/<int:item_id>", methods=["PUT"])
@validate_json(["name", "price", "category"])
def update_item(item_id):
    if item_id not in items_db:
        return jsonify({"error": "Елемент не знайдено"}), 404

    data = request.get_json()

    name = str(data["name"]).strip()
    price = float(data["price"])
    category = str(data["category"]).strip()

    if not name:
        return jsonify({"error": "Назва не може бути порожньою"}), 400

    if price <= 0:
        return jsonify({"error": "Ціна має бути більшою за 0"}), 400

    items_db[item_id] = {
        "id": item_id,
        "name": name,
        "price": price,
        "category": category,
    }

    return jsonify(items_db[item_id]), 200


@app_1_2.route("/api/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    if item_id not in items_db:
        return jsonify({"error": "Елемент не знайдено"}), 404

    del items_db[item_id]

    return "", 204


@app_1_2.errorhandler(404)
def not_found_1_2(error):
    return jsonify({"error": "Ресурс не знайдено"}), 404


@app_1_2.errorhandler(400)
def bad_request_1_2(error):
    return jsonify({"error": "Некоректний запит"}), 400


# ============================================================
# ЗАВДАННЯ 1.3
# Cookies та sessions у Flask
# ============================================================

app_1_3 = Flask(__name__)
app_1_3.secret_key = "super-secret-key-for-session"

products_db = {
    1: {"name": "Ноутбук", "price": 25000},
    2: {"name": "Смартфон", "price": 12000},
    3: {"name": "Навушники", "price": 2000},
}


@app_1_3.route("/set-theme/<theme>")
def set_theme(theme):
    response = make_response(jsonify({"message": f"Тему встановлено: {theme}"}))
    response.set_cookie(
        "theme",
        theme,
        max_age=30 * 24 * 60 * 60,
        httponly=True,
        samesite="Lax"
    )
    return response


@app_1_3.route("/get-theme")
def get_theme():
    theme = request.cookies.get("theme", "light")
    return jsonify({"theme": theme})


@app_1_3.route("/set-language/<lang>")
def set_language(lang):
    response = make_response(jsonify({"message": f"Мову встановлено: {lang}"}))
    response.set_cookie(
        "language",
        lang,
        max_age=30 * 24 * 60 * 60,
        httponly=True,
        samesite="Lax"
    )
    return response


@app_1_3.route("/preferences")
def preferences():
    return jsonify({
        "cookies": dict(request.cookies),
        "theme": request.cookies.get("theme", "light"),
        "language": request.cookies.get("language", "uk"),
    })


@app_1_3.route("/cart/add/<int:product_id>")
def add_to_cart(product_id):
    if product_id not in products_db:
        return jsonify({"error": "Товар не знайдено"}), 404

    cart = session.get("cart", [])
    cart.append(product_id)
    session["cart"] = cart

    return jsonify({
        "message": "Товар додано до кошика",
        "cart": session["cart"]
    })


@app_1_3.route("/cart")
def view_cart():
    cart_ids = session.get("cart", [])
    cart_products = []

    for product_id in cart_ids:
        product = products_db.get(product_id)
        if product:
            cart_products.append({
                "id": product_id,
                "name": product["name"],
                "price": product["price"],
            })

    return jsonify({
        "cart": cart_products,
        "count": len(cart_products),
    })


@app_1_3.route("/cart/clear")
def clear_cart():
    session["cart"] = []
    return jsonify({"message": "Кошик очищено"})


@app_1_3.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")

    if not username:
        data = request.get_json(silent=True) or {}
        username = data.get("username")

    if not username:
        return jsonify({"error": "Потрібно передати username"}), 400

    session["username"] = username

    return jsonify({"message": f"Користувач {username} увійшов у систему"})


@app_1_3.route("/logout")
def logout():
    session.pop("username", None)
    return jsonify({"message": "Вихід виконано"})


@app_1_3.route("/profile")
def profile():
    username = session.get("username")

    if not username:
        return jsonify({"error": "Користувач не авторизований"}), 401

    return jsonify({
        "username": username,
        "message": "Це профіль користувача",
    })


# ============================================================
# CRUD: Create, Read, Update, Delete для блогу
# ============================================================

app_crud = Flask(__name__)
app_crud.secret_key = "blog-secret-key"

posts_db_crud = [
    {
        "id": 1,
        "title": "Перша публікація",
        "content": "Це зміст першої публікації.",
        "author": "Іван",
        "created_at": "2025-01-15",
    },
    {
        "id": 2,
        "title": "Друга публікація",
        "content": "Це зміст другої публікації.",
        "author": "Марія",
        "created_at": "2025-01-20",
    },
]
next_post_id_crud = 3

LIST_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Блог</title>
</head>
<body>
    <h1>Публікації</h1>

    {% with messages = get_flashed_messages() %}
        {% if messages %}
            <div style="color: green;">{{ messages[0] }}</div>
        {% endif %}
    {% endwith %}

    <a href="{{ url_for('crud_post_create') }}">+ Нова публікація</a>
    <hr>

    {% for post in posts %}
        <article>
            <h2>
                <a href="{{ url_for('crud_post_detail', post_id=post.id) }}">
                    {{ post.title }}
                </a>
            </h2>
            <p>{{ post.content[:100] }}...</p>
            <small>{{ post.author }} | {{ post.created_at }}</small>
        </article>
        <hr>
    {% endfor %}

    <p>Сторінка {{ page }}</p>
</body>
</html>
"""

DETAIL_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>{{ post.title }}</title>
</head>
<body>
    <h1>{{ post.title }}</h1>
    <p>{{ post.content }}</p>
    <p><strong>Автор:</strong> {{ post.author }}</p>
    <p><strong>Дата:</strong> {{ post.created_at }}</p>

    <a href="{{ url_for('crud_post_edit', post_id=post.id) }}">Редагувати</a> |
    <a href="{{ url_for('crud_post_delete', post_id=post.id) }}">Видалити</a> |
    <a href="{{ url_for('crud_post_list') }}">Назад до списку</a>
</body>
</html>
"""

FORM_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>{{ form_title }}</title>
</head>
<body>
    <h1>{{ form_title }}</h1>

    <form method="POST">
        <label>Заголовок:</label><br>
        <input type="text" name="title" value="{{ post.title if post else '' }}" required style="width:400px;"><br><br>

        <label>Автор:</label><br>
        <input type="text" name="author" value="{{ post.author if post else '' }}" required><br><br>

        <label>Зміст:</label><br>
        <textarea name="content" rows="10" cols="50" required>{{ post.content if post else '' }}</textarea><br><br>

        <button type="submit">{{ button_text }}</button>
        <a href="{{ url_for('crud_post_list') }}">Скасувати</a>
    </form>
</body>
</html>
"""

DELETE_CONFIRM_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Видалення</title>
</head>
<body>
    <h1>Підтвердження видалення</h1>

    <p>Ви дійсно бажаєте видалити публікацію "<strong>{{ post.title }}</strong>"?</p>

    <form method="POST">
        <button type="submit" style="color: red;">Так, видалити</button>
        <a href="{{ url_for('crud_post_detail', post_id=post.id) }}">Скасувати</a>
    </form>
</body>
</html>
"""


def find_post(post_id):
    return next((post for post in posts_db_crud if post["id"] == post_id), None)


@app_crud.route("/")
def crud_home():
    return redirect(url_for("crud_post_list"))


@app_crud.route("/posts")
def crud_post_list():
    page = int(request.args.get("page", 1))
    per_page = 5

    start = (page - 1) * per_page
    end = start + per_page

    posts = posts_db_crud[start:end]

    return render_template_string(LIST_TEMPLATE, posts=posts, page=page)


@app_crud.route("/posts/<int:post_id>")
def crud_post_detail(post_id):
    post = find_post(post_id)

    if post is None:
        abort(404)

    return render_template_string(DETAIL_TEMPLATE, post=post)


@app_crud.route("/posts/create", methods=["GET", "POST"])
def crud_post_create():
    global next_post_id_crud

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        content = request.form.get("content", "").strip()

        if not title or not author or not content:
            flash("Усі поля обов'язкові.")
            return redirect(url_for("crud_post_create"))

        post = {
            "id": next_post_id_crud,
            "title": title,
            "author": author,
            "content": content,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }

        posts_db_crud.append(post)
        next_post_id_crud += 1

        flash("Публікацію створено успішно.")
        return redirect(url_for("crud_post_detail", post_id=post["id"]))

    return render_template_string(
        FORM_TEMPLATE,
        form_title="Створення публікації",
        button_text="Створити",
        post=None
    )


@app_crud.route("/posts/<int:post_id>/edit", methods=["GET", "POST"])
def crud_post_edit(post_id):
    post = find_post(post_id)

    if post is None:
        abort(404)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        content = request.form.get("content", "").strip()

        if not title or not author or not content:
            flash("Усі поля обов'язкові.")
            return redirect(url_for("crud_post_edit", post_id=post_id))

        post["title"] = title
        post["author"] = author
        post["content"] = content

        flash("Публікацію оновлено успішно.")
        return redirect(url_for("crud_post_detail", post_id=post_id))

    return render_template_string(
        FORM_TEMPLATE,
        form_title="Редагування публікації",
        button_text="Зберегти",
        post=post
    )


@app_crud.route("/posts/<int:post_id>/delete", methods=["GET", "POST"])
def crud_post_delete(post_id):
    post = find_post(post_id)

    if post is None:
        abort(404)

    if request.method == "POST":
        posts_db_crud.remove(post)
        flash("Публікацію видалено.")
        return redirect(url_for("crud_post_list"))

    return render_template_string(DELETE_CONFIRM_TEMPLATE, post=post)


@app_crud.errorhandler(404)
def crud_not_found(error):
    return "<h1>404</h1><p>Публікацію не знайдено.</p>", 404


# ============================================================
# REST API для ресурсу Студент
# ============================================================

app_students = Flask(__name__)

students_db = {}
next_student_id = 1


def seed_students():
    global next_student_id

    if students_db:
        return

    test_students = [
        {"name": "Іваненко О.", "group": "КІ-21", "email": "ivan@kpi.ua", "gpa": 85.5},
        {"name": "Петренко М.", "group": "КІ-21", "email": "petro@kpi.ua", "gpa": 92.0},
        {"name": "Сидоренко А.", "group": "КІ-22", "email": "syd@kpi.ua", "gpa": 78.3},
        {"name": "Коваль Л.", "group": "КІ-22", "email": "koval@kpi.ua", "gpa": 95.1},
    ]

    for student in test_students:
        students_db[next_student_id] = {
            **student,
            "id": next_student_id,
            "created_at": datetime.now().isoformat(),
        }
        next_student_id += 1


def validate_student_data(data, partial=False):
    errors = {}

    if not partial:
        for field in ["name", "group", "email", "gpa"]:
            if field not in data:
                errors[field] = "Поле є обов'язковим"

    if "name" in data and not str(data["name"]).strip():
        errors["name"] = "Ім'я не може бути порожнім"

    if "group" in data and not str(data["group"]).strip():
        errors["group"] = "Група не може бути порожньою"

    if "email" in data:
        email = str(data["email"]).strip()
        if "@" not in email:
            errors["email"] = "Некоректний email"

    if "gpa" in data:
        try:
            gpa = float(data["gpa"])
            if gpa < 0 or gpa > 100:
                errors["gpa"] = "GPA має бути в діапазоні 0-100"
        except ValueError:
            errors["gpa"] = "GPA має бути числом"

    return errors


def email_exists(email, ignore_id=None):
    for student_id, student in students_db.items():
        if student["email"] == email and student_id != ignore_id:
            return True
    return False


@app_students.route("/api/students", methods=["GET"])
def get_students():
    seed_students()

    group = request.args.get("group")
    min_gpa = request.args.get("min_gpa", type=float)
    sort_by = request.args.get("sort_by", "id")
    order = request.args.get("order", "asc")
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    students = list(students_db.values())

    if group:
        students = [student for student in students if student["group"] == group]

    if min_gpa is not None:
        students = [student for student in students if student["gpa"] >= min_gpa]

    if sort_by in ["id", "name", "group", "gpa"]:
        students = sorted(students, key=lambda s: s[sort_by], reverse=(order == "desc"))

    total = len(students)

    start = (page - 1) * per_page
    end = start + per_page
    students = students[start:end]

    return jsonify({
        "count": total,
        "page": page,
        "per_page": per_page,
        "students": students,
    })


@app_students.route("/api/students", methods=["POST"])
def create_student():
    global next_student_id

    seed_students()

    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Очікується JSON"}), 400

    errors = validate_student_data(data)

    if errors:
        return jsonify({"errors": errors}), 400

    email = data["email"].strip()

    if email_exists(email):
        return jsonify({"error": "Email вже використовується"}), 400

    student = {
        "id": next_student_id,
        "name": data["name"].strip(),
        "group": data["group"].strip(),
        "email": email,
        "gpa": float(data["gpa"]),
        "created_at": datetime.now().isoformat(),
    }

    students_db[next_student_id] = student
    next_student_id += 1

    return jsonify(student), 201


@app_students.route("/api/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    seed_students()

    student = students_db.get(student_id)

    if student is None:
        return jsonify({"error": "Студента не знайдено"}), 404

    return jsonify(student)


@app_students.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    seed_students()

    if student_id not in students_db:
        return jsonify({"error": "Студента не знайдено"}), 404

    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Очікується JSON"}), 400

    errors = validate_student_data(data)

    if errors:
        return jsonify({"errors": errors}), 400

    email = data["email"].strip()

    if email_exists(email, ignore_id=student_id):
        return jsonify({"error": "Email вже використовується"}), 400

    students_db[student_id].update({
        "name": data["name"].strip(),
        "group": data["group"].strip(),
        "email": email,
        "gpa": float(data["gpa"]),
    })

    return jsonify(students_db[student_id]), 200


@app_students.route("/api/students/<int:student_id>", methods=["PATCH"])
def patch_student(student_id):
    seed_students()

    if student_id not in students_db:
        return jsonify({"error": "Студента не знайдено"}), 404

    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Очікується JSON"}), 400

    errors = validate_student_data(data, partial=True)

    if errors:
        return jsonify({"errors": errors}), 400

    if "email" in data and email_exists(data["email"].strip(), ignore_id=student_id):
        return jsonify({"error": "Email вже використовується"}), 400

    allowed_fields = ["name", "group", "email", "gpa"]

    for field in allowed_fields:
        if field in data:
            if field == "gpa":
                students_db[student_id][field] = float(data[field])
            else:
                students_db[student_id][field] = str(data[field]).strip()

    return jsonify(students_db[student_id]), 200


@app_students.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    seed_students()

    if student_id not in students_db:
        return jsonify({"error": "Студента не знайдено"}), 404

    del students_db[student_id]

    return "", 204


@app_students.route("/api/students/stats", methods=["GET"])
def students_stats():
    seed_students()

    students = list(students_db.values())

    if not students:
        return jsonify({
            "total": 0,
            "avg_gpa": 0,
            "groups": {},
            "top_students": [],
        })

    total = len(students)
    avg_gpa = sum(student["gpa"] for student in students) / total

    groups = {}
    for student in students:
        groups[student["group"]] = groups.get(student["group"], 0) + 1

    top_students = sorted(students, key=lambda s: s["gpa"], reverse=True)[:3]

    return jsonify({
        "total": total,
        "avg_gpa": round(avg_gpa, 2),
        "groups": groups,
        "top_students": top_students,
    })


@app_students.errorhandler(404)
def students_not_found(error):
    return jsonify({"error": "Ресурс не знайдено", "status": 404}), 404


@app_students.errorhandler(400)
def students_bad_request(error):
    return jsonify({"error": "Некоректний запит", "status": 400}), 400


# ============================================================
# REST API: серіалізація, фільтрація, обробка помилок
# ============================================================

app_students_v2 = Flask(__name__)

students_db_v2 = {}
next_student_id_v2 = 1


class APIError(Exception):
    """Клас для централізованої обробки помилок API."""
    def __init__(self, message: str, status_code: int = 400, details: dict = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}


class StudentSerializer:
    """Серіалізатор для перетворення даних студента."""

    @staticmethod
    def serialize(student: dict, fields: list[str] | None = None) -> dict:
        result = dict(student)

        if "created_at" in result:
            result["created_at_formatted"] = result["created_at"][:10]

        result["status"] = "excellent" if result.get("gpa", 0) >= 90 else "regular"

        if fields:
            allowed = set(fields)
            result = {key: value for key, value in result.items() if key in allowed}

        return result

    @staticmethod
    def deserialize(data: dict, partial: bool = False) -> tuple[dict, dict]:
        errors = {}
        cleaned = {}

        required = ["name", "group", "email", "gpa"]

        if not partial:
            for field in required:
                if field not in data:
                    errors[field] = "Обов'язкове поле"

        if "name" in data:
            name = str(data["name"]).strip()
            if not name:
                errors["name"] = "Ім'я не може бути порожнім"
            else:
                cleaned["name"] = name

        if "group" in data:
            group = str(data["group"]).strip()
            if not group:
                errors["group"] = "Група не може бути порожньою"
            else:
                cleaned["group"] = group

        if "email" in data:
            email = str(data["email"]).strip()
            if "@" not in email:
                errors["email"] = "Некоректний email"
            else:
                cleaned["email"] = email

        if "gpa" in data:
            try:
                gpa = float(data["gpa"])
                if gpa < 0 or gpa > 100:
                    errors["gpa"] = "GPA має бути в діапазоні 0-100"
                else:
                    cleaned["gpa"] = gpa
            except ValueError:
                errors["gpa"] = "GPA має бути числом"

        return cleaned, errors

    @staticmethod
    def serialize_list(students: list[dict], fields: list[str] | None = None) -> list[dict]:
        return [StudentSerializer.serialize(student, fields) for student in students]


@app_students_v2.before_request
def log_request():
    request.start_time = time.time()
    print(f"[{datetime.now().isoformat()}] {request.method} {request.path}")


@app_students_v2.after_request
def add_headers(response):
    duration = time.time() - getattr(request, "start_time", time.time())
    response.headers["X-Request-Time"] = str(round(duration, 4))
    response.headers["Access-Control-Allow-Origin"] = "*"
    return response


def require_api_key(f):
    """Декоратор для перевірки API-ключа."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        api_key = request.headers.get("X-API-Key")

        if api_key != "secret-api-key-123":
            return jsonify({"error": "Невірний API-ключ"}), 401

        return f(*args, **kwargs)
    return wrapper


def seed_students_v2():
    global next_student_id_v2

    if students_db_v2:
        return

    test_students = [
        {"name": "Іваненко О.", "group": "КІ-21", "email": "ivan@kpi.ua", "gpa": 85.5},
        {"name": "Петренко М.", "group": "КІ-21", "email": "petro@kpi.ua", "gpa": 92.0},
        {"name": "Сидоренко А.", "group": "КІ-22", "email": "syd@kpi.ua", "gpa": 78.3},
        {"name": "Коваль Л.", "group": "КІ-22", "email": "koval@kpi.ua", "gpa": 95.1},
    ]

    for student in test_students:
        students_db_v2[next_student_id_v2] = {
            **student,
            "id": next_student_id_v2,
            "created_at": datetime.now().isoformat(),
        }
        next_student_id_v2 += 1


@app_students_v2.route("/api/v2/students", methods=["GET"])
def get_students_v2():
    seed_students_v2()

    fields_param = request.args.get("fields")
    fields = fields_param.split(",") if fields_param else None

    search = request.args.get("search", "").lower()
    sort = request.args.get("sort", "id")
    order = request.args.get("order", "asc")

    students = list(students_db_v2.values())

    if search:
        students = [
            student for student in students
            if search in student["name"].lower()
            or search in student["group"].lower()
            or search in student["email"].lower()
        ]

    if sort in ["id", "name", "group", "gpa"]:
        students = sorted(students, key=lambda s: s[sort], reverse=(order == "desc"))

    return jsonify({
        "count": len(students),
        "students": StudentSerializer.serialize_list(students, fields),
    })


@app_students_v2.route("/api/v2/students", methods=["POST"])
@require_api_key
def create_student_v2():
    global next_student_id_v2

    seed_students_v2()

    data = request.get_json(silent=True)

    if data is None:
        raise APIError("Очікується JSON", 400)

    cleaned, errors = StudentSerializer.deserialize(data)

    if errors:
        raise APIError("Помилка валідації", 422, errors)

    for student in students_db_v2.values():
        if student["email"] == cleaned["email"]:
            raise APIError("Email вже існує", 400)

    student = {
        **cleaned,
        "id": next_student_id_v2,
        "created_at": datetime.now().isoformat(),
    }

    students_db_v2[next_student_id_v2] = student
    next_student_id_v2 += 1

    return jsonify(StudentSerializer.serialize(student)), 201


@app_students_v2.errorhandler(APIError)
def handle_api_error(error):
    response = {
        "error": error.message,
        "status": error.status_code,
        "details": error.details,
        "timestamp": datetime.now().isoformat(),
    }
    return jsonify(response), error.status_code


@app_students_v2.errorhandler(404)
def handle_404_v2(error):
    return jsonify({
        "error": "Ресурс не знайдено",
        "status": 404,
        "timestamp": datetime.now().isoformat(),
    }), 404


# ============================================================
# Головне меню для запуску потрібної частини
# ============================================================

def main():
    print("Оберіть, який додаток запустити:")
    print("1 - ПР 6, завдання 1.1, маршрутизація")
    print("2 - ПР 6, завдання 1.2, API items")
    print("3 - ПР 6, завдання 1.3, cookies і sessions")
    print("4 - ПР 7, завдання 2.1-2.2, CRUD блог")
    print("5 - ПР 7, завдання 3.1, REST API students")
    print("6 - ПР 7, завдання 3.2, REST API students v2")

    choice = input("Ваш вибір: ")

    if choice == "1":
        app_1_1.run(debug=True, port=5000)
    elif choice == "2":
        app_1_2.run(debug=True, port=5001)
    elif choice == "3":
        app_1_3.run(debug=True, port=5002)
    elif choice == "4":
        app_crud.run(debug=True, port=5003)
    elif choice == "5":
        seed_students()
        app_students.run(debug=True, port=5005)
    elif choice == "6":
        seed_students_v2()
        app_students_v2.run(debug=True, port=5006)
    else:
        print("Невірний вибір.")


if __name__ == "__main__":
    main()
