import streamlit as st

from sgea.src.frontend.viewmodels.auth_vm import AuthViewModel
from sgea.src.frontend.views.components import render_hero


def render_auth_view(auth_vm: AuthViewModel) -> None:
    render_hero(
        title="SGEA — Eventos Acadêmicos",
        subtitle="Arquitetura SOA + Microsserviços gRPC com interface MVVM reativa.",
        badge="Portal Universitário",
        chips=["JWT + RBAC", "gRPC", "SOA", "Database-per-Service"],
    )

    if toast := auth_vm.pop_toast():
        st.toast(toast, icon=":material/check_circle:")

    _, col_center, _ = st.columns([1, 1.4, 1])
    with col_center:
        with st.container(key="auth_panel"):
            tab_login, tab_register = st.tabs(["Entrar", "Criar Conta"])

            with tab_login:
                with st.form("login_form"):
                    email = st.text_input(
                        "E-mail institucional",
                        placeholder="admin@sgea.edu.br",
                    )
                    password = st.text_input(
                        "Senha",
                        type="password",
                        placeholder="••••••••",
                    )
                    submitted = st.form_submit_button(
                        "Entrar",
                        type="primary",
                        icon=":material/login:",
                        width="stretch",
                    )
                    if submitted:
                        if auth_vm.login(email, password):
                            st.rerun()

                if auth_vm.error_message:
                    st.error(auth_vm.error_message, icon=":material/error:")

                st.caption(
                    "Admin padrão de avaliação: `admin@sgea.edu.br` / `admin123`"
                )

            with tab_register:
                with st.form("register_form", clear_on_submit=True):
                    name = st.text_input("Nome completo")
                    reg_email = st.text_input("E-mail")
                    reg_password = st.text_input(
                        "Senha (mín. 6 caracteres)", type="password"
                    )
                    reg_sub = st.form_submit_button(
                        "Cadastrar como Participante",
                        icon=":material/person_add:",
                        width="stretch",
                    )
                    if reg_sub:
                        if auth_vm.register(name, reg_email, reg_password):
                            st.rerun()

                if auth_vm.error_message:
                    st.error(auth_vm.error_message, icon=":material/error:")
