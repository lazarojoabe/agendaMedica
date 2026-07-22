import os
from flask import Flask, jsonify

app = Flask(__name__)

AGENDAMENTOS = [
    {
        "paciente": "Maria Oliveira",
        "cpf": "123.456.789-00",
        "medico": "Dr. Carlos Souza",
        "especialidade": "Cardiologia",
        "data": "2026-07-22",
        "horario": "09:00",
        "convenio": "Unimed",
        "status": "confirmado",
    },
    {
        "paciente": "Joao Pereira",
        "cpf": "987.654.321-00",
        "medico": "Dra. Ana Lima",
        "especialidade": "Dermatologia",
        "data": "2026-07-22",
        "horario": "10:30",
        "convenio": "Bradesco Saude",
        "status": "pendente",
    },
    {
        "paciente": "Fernanda Costa",
        "cpf": "111.222.333-44",
        "medico": "Dr. Carlos Souza",
        "especialidade": "Cardiologia",
        "data": "2026-07-23",
        "horario": "14:00",
        "convenio": "Particular",
        "status": "cancelado",
    },
    {
        "paciente": "Ricardo Alves",
        "cpf": "222.333.444-55",
        "medico": "Dra. Patricia Nunes",
        "especialidade": "Ortopedia",
        "data": "2026-07-23",
        "horario": "16:15",
        "convenio": "SulAmerica",
        "status": "confirmado",
    },
    {
        "paciente": "Beatriz Santos",
        "cpf": "333.444.555-66",
        "medico": "Dra. Ana Lima",
        "especialidade": "Dermatologia",
        "data": "2026-07-24",
        "horario": "08:45",
        "convenio": "Unimed",
        "status": "confirmado",
    },
]


@app.route("/agendamentos")
def agendamentos():
    return jsonify(AGENDAMENTOS)


@app.route("/agendamentos/vazio")
def agendamentos_vazio():
    return jsonify([])


if __name__ == "__main__":
    port = int(os.environ.get("MOCK_API_PORT", "5001"))
    app.run(host="0.0.0.0", port=port)
