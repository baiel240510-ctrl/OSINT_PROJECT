from flask import Flask, request, redirect, session, render_template_string
from database import create_database, register_user, login_user, get_users_count

app = Flask(__name__)
app.secret_key = "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET_KEY"

create_database()

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OSINT PROJECT</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    font-family: Arial, sans-serif;
    color: white;
    background: radial-gradient(circle at top, #26334f, #080b13 65%);
}
.card {
    width: 380px;
    max-width: 92%;
    padding: 35px;
    border: 1px solid #ffffff25;
    border-radius: 25px;
    background: #ffffff0c;
    backdrop-filter: blur(20px);
    box-shadow: 0 20px 70px #0008;
}
h1 { text-align: center; }
p { color: #aab3c5; text-align: center; }
input {
    width: 100%;
    padding: 14px;
    margin: 9px 0;
    border: 1px solid #ffffff25;
    border-radius: 12px;
    background: #ffffff10;
    color: white;
}
button {
    width: 100%;
    padding: 14px;
    margin-top: 12px;
    border: 0;
    border-radius: 12px;
    color: white;
    background: #3478f6;
    cursor: pointer;
}
a { color: #75a7ff; }
.message { color: #ffaaaa; }
</style>
</head>
<body>
<div class="card">
<h1>OSINT PROJECT</h1>
<p>{{ subtitle }}</p>

{% if message %}
<p class="message">{{ message }}</p>
{% endif %}

{{ content|safe }}
</div>
</body>
</html>
"""

@app.route("/")
def home():
    if "username" in session:
        return redirect("/dashboard")
    return redirect("/login")


@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]

        if not username or not email or len(password) < 8:
            message = "Заполни все поля. Пароль — минимум 8 символов."
        else:
            success, result = register_user(username, email, password)
            if success:
                return redirect("/login")
            message = result

    content = """
    <form method="POST">
    <input name="username" placeholder="Username" required>
    <input name="email" type="email" placeholder="Email" required>
    <input name="password" type="password" placeholder="Password (8+)" required>
    <button type="submit">REGISTER</button>
    </form>
    <p>Уже есть аккаунт? <a href="/login">Войти</a></p>
    """

    return render_template_string(
        HTML, subtitle="Создай свой аккаунт",
        content=content, message=message
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        user = login_user(username, password)

        if user:
            session["username"] = user["username"]
            session["user_id"] = user["id"]
            return redirect("/dashboard")

        message = "Неверный Username или пароль."

    content = """
    <form method="POST">
    <input name="username" placeholder="Username" required>
    <input name="password" type="password" placeholder="Password" required>
    <button type="submit">LOGIN</button>
    </form>
    <p>Нет аккаунта? <a href="/register">Регистрация</a></p>
    """

    return render_template_string(
        HTML, subtitle="Вход в систему",
        content=content, message=message
    )


@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect("/login")

    content = f"""
    <h2>Привет, {session['username']}!</h2>
    <p>Ты успешно вошёл в систему.</p>
    <p>Всего пользователей: {get_users_count()}</p>
    <p><a href="/logout">Выйти</a></p>
    """

    return render_template_string(
        HTML, subtitle="Личный кабинет",
        content=content, message=""
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)