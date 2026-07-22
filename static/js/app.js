const colunas = [
    { title: "Data", field: "data", width: 100 },
    { title: "Horario", field: "horario", width: 90 },
    { title: "Paciente", field: "paciente" },
    { title: "CPF", field: "cpf", width: 140 },
    { title: "Medico", field: "medico" },
    { title: "Especialidade", field: "especialidade" },
    { title: "Convenio", field: "convenio" },
    { title: "Status", field: "status", width: 110 },
];

const tabela = new Tabulator("#tabela-agendamentos", {
    columns: colunas,
    layout: "fitColumns",
    placeholder: "Nenhum agendamento disponivel",
    data: [],
});

const campoBusca = document.getElementById("campo-busca");
const botaoBuscar = document.getElementById("botao-buscar");
const botaoLimpar = document.getElementById("botao-limpar");
const caixaMensagem = document.getElementById("mensagem");

function mostrarMensagem(texto) {
    caixaMensagem.textContent = texto || "";
}

function carregarAgendamentos(termo) {
    mostrarMensagem("");
    let url = "/api/agendamentos";
    if (termo) {
        url += "?q=" + encodeURIComponent(termo);
    }

    fetch(url)
        .then(function (resp) {
            return resp.json().then(function (corpo) {
                return { status: resp.status, corpo: corpo };
            });
        })
        .then(function (resultado) {
            if (resultado.status !== 200) {
                tabela.setData([]);
                mostrarMensagem(resultado.corpo.erro || "Nao foi possivel carregar os agendamentos");
                return;
            }

            const agendamentos = resultado.corpo.agendamentos || [];
            tabela.setData(agendamentos);

            if (agendamentos.length === 0) {
                mostrarMensagem("Nenhum registro encontrado");
            }
        })
        .catch(function () {
            tabela.setData([]);
            mostrarMensagem("Falha de comunicacao com o servidor");
        });
}

botaoBuscar.addEventListener("click", function () {
    carregarAgendamentos(campoBusca.value.trim());
});

botaoLimpar.addEventListener("click", function () {
    campoBusca.value = "";
    carregarAgendamentos("");
});

campoBusca.addEventListener("keydown", function (evento) {
    if (evento.key === "Enter") {
        carregarAgendamentos(campoBusca.value.trim());
    }
});

carregarAgendamentos("");
