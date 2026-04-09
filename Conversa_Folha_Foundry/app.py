from __future__ import annotations

from assistant_service import FoundryConversationService
from config import get_settings
from create_db import build_database
from governance import governance_roles_status, load_governance_catalog

import streamlit as st


settings = get_settings()
st.set_page_config(page_title=settings.app_title, page_icon=":office:", layout="wide")

st.title("Conversa com a Folha - Foundry")
st.caption(
    f"Projeto {settings.project_name} {settings.project_version} | modo {settings.runtime_mode_label} | modelo principal {settings.foundry_model_deployment}"
)

if "service" not in st.session_state:
    build_database()
    st.session_state.service = FoundryConversationService(settings)
    st.session_state.catalog = load_governance_catalog(settings.governance_catalog_path)
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Ambiente v6 inicializado. Pergunte sobre a folha em linguagem natural. "
                "As consultas sao auditadas e exigem revisao humana para uso administrativo."
            ),
        }
    ]

with st.sidebar:
    st.subheader("Governanca")
    st.write(f"Prompt catalogado: {st.session_state.catalog['prompt']['id']}")
    st.write(f"Modelo principal: {st.session_state.catalog['modelo']['principal']}")
    st.write(f"Fallback: {st.session_state.catalog['modelo']['fallback']}")
    st.write(f"Banco: {settings.db_path.name}")
    st.write(f"Trilha de auditoria: {settings.audit_log_path.name}")
    st.write(f"Live aprovado: {'sim' if settings.foundry_live_approved else 'nao'}")
    for papel, status in governance_roles_status(st.session_state.catalog).items():
        st.write(f"{papel.upper()}: {status['titular']} ({status['status']})")

if settings.live_mode_requested and not settings.live_mode_enabled:
    st.warning("Endpoint Foundry configurado sem aprovacao formal de go-live. O sistema permanece em modo mock-controlado por governanca.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sql_query"):
            st.code(message["sql_query"], language="sql")
        if message.get("warnings"):
            for warning in message["warnings"]:
                st.warning(warning)

if prompt := st.chat_input("Pergunte sobre servidores, remuneracoes ou medias por orgao"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Consultando a base governada e sintetizando resposta..."):
            interaction = st.session_state.service.ask(prompt)

        st.markdown(interaction.answer)
        st.code(interaction.sql_query, language="sql")
        st.caption(
            f"trace_id={interaction.trace_id} | deployment={interaction.deployment} | modo={interaction.mode} | risco={interaction.risk_level} | linhas={interaction.row_count}"
        )
        for warning in interaction.warnings:
            st.warning(warning)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": interaction.answer,
            "sql_query": interaction.sql_query,
            "warnings": interaction.warnings,
        }
    )