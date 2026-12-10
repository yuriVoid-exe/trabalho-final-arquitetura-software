import streamlit as st

from sgea.src.frontend.models.dtos import UserDTO
from sgea.src.frontend.services.api_client import ApiError, SgeaApiClient


class AuthViewModel:
    def __init__(self, api: SgeaApiClient) -> None:
        self.api = api
        st.session_state.setdefault("auth_token", None)
        st.session_state.setdefault("auth_user", None)
        st.session_state.setdefault("auth_error", None)
        st.session_state.setdefault("auth_toast", None)

    @property
    def is_authenticated(self) -> bool:
        return bool(st.session_state.auth_token and st.session_state.auth_user)

    @property
    def token(self) -> str:
        return st.session_state.auth_token or ""

    @property
    def current_user(self) -> UserDTO | None:
        return st.session_state.auth_user

    @property
    def role(self) -> str:
        return self.current_user.role if self.current_user else ""

    @property
    def error_message(self) -> str | None:
        return st.session_state.auth_error

    def pop_toast(self) -> str | None:
        msg = st.session_state.auth_toast
        st.session_state.auth_toast = None
        return msg

    def login(self, email: str, password: str) -> bool:
        st.session_state.auth_error = None
        try:
            session = self.api.login(email.strip(), password)
            st.session_state.auth_token = session.access_token
            st.session_state.auth_user = session.user
            st.session_state.auth_toast = f"Bem-vindo(a), {session.user.name}!"
            return True
        except ApiError as exc:
            st.session_state.auth_error = exc.detail
            return False

    def register(self, name: str, email: str, password: str) -> bool:
        st.session_state.auth_error = None
        try:
            self.api.register_participant(name.strip(), email.strip(), password)
            st.session_state.auth_toast = (
                "Conta criada com sucesso! Faça login para continuar."
            )
            return True
        except ApiError as exc:
            st.session_state.auth_error = exc.detail
            return False

    def logout(self) -> None:
        for key in list(st.session_state.keys()):
            del st.session_state[key]
