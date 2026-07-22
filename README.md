# Agenda Medica

Aplicacao web para login e consulta de agendamentos medicos, desenvolvida em Flask.

## Descricao da solucao

O projeto e composto por dois servicos:

- **web**: aplicacao Flask com tela de login, banco SQLite para usuarios e a tela
  principal que exibe os agendamentos em uma tabela (Tabulator), com busca por
  paciente, CPF ou medico.
- **mock_api**: servico Flask separado que simula a API externa de agendamentos,
  retornando os dados em JSON.

Apos o login, a aplicacao principal faz uma requisicao HTTP para o `mock_api` e
repassa os dados tratados para o front-end, que os exibe na tabela.

## Tecnologias utilizadas

- Python 3.11 / Flask
- SQLite
- Tabulator (via CDN) para renderizacao da tabela
- Docker e docker-compose
- pytest para testes automatizados

## Como executar com Docker

1. Copie o arquivo de variaveis de ambiente:

```
cp .env.example .env
```

2. Suba os containers:

```
docker-compose up --build
```

3. Acesse a aplicacao em `http://localhost:5000`.

O banco SQLite e criado e populado automaticamente na inicializacao do container
`web` (script `seed.py` roda antes do servidor subir).

## Credenciais do usuario de teste

```
usuario: medico.teste
senha:   senha123
```

## Executando sem Docker

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# em um terminal
python mock_api/server.py

# em outro terminal
python seed.py
python app.py
```

A aplicacao principal sobe em `http://localhost:5000` e o mock da API em
`http://localhost:5001`.

## Exemplos de uso

- Acessar `/login` e autenticar com as credenciais do usuario de teste.
- Na tela principal, digitar um nome, CPF ou medico no campo de busca e clicar em
  "Buscar" para filtrar os agendamentos.
- Clicar em "Limpar" para voltar a lista completa.
- Clicar em "Sair" para encerrar a sessao.

## Testes

```
pip install -r requirements.txt
pytest tests/ -v
```

Os testes cobrem: login valido, login invalido, bloqueio de acesso sem sessao,
falha simulada da API de agendamentos e busca sem resultados.

## Tratamento de falhas

- Credenciais invalidas: mensagem exibida na propria tela de login.
- Erro de conexao com o banco: tratado e registrado em log, sem quebrar a pagina.
- API de agendamentos fora do ar ou com timeout: a tela principal exibe uma
  mensagem amigavel e a tabela mostra "Nenhum agendamento disponivel".
- Resposta vazia, invalida ou com campos obrigatorios ausentes: registros
  incompletos sao descartados e logados; se a lista final ficar vazia, a tabela
  informa que nao ha agendamentos.
- Busca sem correspondencia: mensagem "Nenhum registro encontrado".

## Decisoes tecnicas e limitacoes conhecidas

- A senha e armazenada com hash (`werkzeug.security`), nunca em texto puro.
- A sessao de login usa o mecanismo padrao de sessions do Flask (cookie assinado).
- A busca e feita no backend, sobre os dados ja retornados pela API mock, para
  manter a logica de filtro em um unico lugar.
- Nao ha paginacao na tabela, pois o volume de dados do desafio e pequeno; em um
  cenario real, isso precisaria ser adicionado.
- O `mock_api` guarda os dados em memoria (lista fixa), entao nao ha persistencia
  de agendamentos entre reinicializacoes do container.
