# Conversa com a Folha

Aplicacao em Streamlit para consultas e simulacoes sobre folha de pagamento com suporte a agentes baseados em LangGraph e integracoes com Groq e OpenAI.

## Requisitos

- Python 3.12
- Dependencias de [requirements.txt](requirements.txt)

## Como executar

1. Crie e ative um ambiente virtual.
2. Instale as dependencias com `pip install -r requirements.txt`.
3. Gere o banco local com `python cria_db.py`.
4. Inicie a interface com `streamlit run app.py`.

## Credenciais

As chaves das APIs sao informadas em tempo de execucao pela barra lateral da aplicacao. Nao publique chaves reais no repositorio.

## Arquivos principais

- `app.py`: interface Streamlit e orquestracao dos agentes.
- `cria_db.py`: criacao e carga do banco SQLite.
- `criacao_banco.sql`: estrutura do banco.
- `folha_pe_200linhas.csv`: base usada para carga inicial.
- `LEIAME.txt`: instrucoes operacionais e exemplos de perguntas.