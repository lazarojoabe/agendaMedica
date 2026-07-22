import os
import logging
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import check_password_hash

from db import init_db, buscar_usuario, registrar_login
from api_client import buscar_agendamentos, ApiIndisponivelError, ApiRespostaInvalidaError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("agenda")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

with app.app_context():
    init_db()


def login_obrigatorio(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("username"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", erro=None)

    username = (request.form.get("username") or "").strip()
    senha = request.form.get("senha") or ""

    if not username or not senha:
        return render_template("login.html", erro="Informe usuario e senha")

    try:
        usuario = buscar_usuario(username)
    except Exception:
        logger.exception("erro de conexao com o banco de dados durante o login")
        return render_template("login.html", erro="Erro interno, tente novamente em instantes")

    if usuario is None or not check_password_hash(usuario["password_hash"], senha):
        registrar_login(username, sucesso=False)
        return render_template("login.html", erro="Usuario ou senha invalidos")

    registrar_login(username, sucesso=True)
    session["username"] = username
    return redirect(url_for("agenda"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_obrigatorio
def agenda():
    return render_template("agenda.html", username=session.get("username"))


@app.route("/api/agendamentos")
@login_obrigatorio
def api_agendamentos():
    termo = (request.args.get("q") or "").strip().lower()

    try:
        agendamentos = buscar_agendamentos()
    except ApiIndisponivelError as exc:
        return jsonify({"erro": str(exc)}), 503
    except ApiRespostaInvalidaError as exc:
        return jsonify({"erro": str(exc)}), 502

    if termo:
        agendamentos = [
            item for item in agendamentos
            if termo in item["paciente"].lower()
            or termo in item["cpf"].lower()
            or termo in item["medico"].lower()
        ]

    return jsonify({"agendamentos": agendamentos})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "0") == "1")
