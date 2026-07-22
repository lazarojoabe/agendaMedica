import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ["DATABASE_PATH"] = tempfile.mktemp(suffix=".db")
os.environ["SECRET_KEY"] = "test-secret"

import pytest
from werkzeug.security import generate_password_hash

import db
import app as app_module
import api_client


@pytest.fixture
def client():
    db.init_db()
    conn = db.get_connection()
    conn.execute(
        "INSERT OR IGNORE INTO usuarios (username, password_hash) VALUES (?, ?)",
        ("usuario.teste", generate_password_hash("senha123")),
    )
    conn.commit()
    conn.close()

    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


def test_login_valido(client):
    resposta = client.post(
        "/login",
        data={"username": "usuario.teste", "senha": "senha123"},
        follow_redirects=False,
    )
    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/")


def test_login_invalido(client):
    resposta = client.post(
        "/login",
        data={"username": "usuario.teste", "senha": "senha-errada"},
    )
    assert resposta.status_code == 200
    assert "invalidos" in resposta.get_data(as_text=True)


def test_agenda_sem_login_redireciona(client):
    resposta = client.get("/", follow_redirects=False)
    assert resposta.status_code == 302
    assert "/login" in resposta.headers["Location"]


def test_agendamentos_sem_login_redireciona(client):
    resposta = client.get("/api/agendamentos", follow_redirects=False)
    assert resposta.status_code == 302


def test_agendamentos_com_falha_de_api(client, monkeypatch):
    client.post("/login", data={"username": "usuario.teste", "senha": "senha123"})

    def falha(*args, **kwargs):
        raise api_client.ApiIndisponivelError("api fora do ar")

    monkeypatch.setattr(app_module, "buscar_agendamentos", falha)

    resposta = client.get("/api/agendamentos")
    assert resposta.status_code == 503
    assert "erro" in resposta.get_json()


def test_agendamentos_busca_sem_resultado(client, monkeypatch):
    client.post("/login", data={"username": "usuario.teste", "senha": "senha123"})

    dados = [
        {
            "paciente": "Maria Oliveira",
            "cpf": "123.456.789-00",
            "medico": "Dr. Carlos Souza",
            "especialidade": "Cardiologia",
            "data": "2026-07-22",
            "horario": "09:00",
            "convenio": "Unimed",
            "status": "confirmado",
        }
    ]

    monkeypatch.setattr(app_module, "buscar_agendamentos", lambda: dados)

    resposta = client.get("/api/agendamentos?q=paciente-inexistente")
    assert resposta.status_code == 200
    assert resposta.get_json()["agendamentos"] == []
