import streamlit as st

from sgea.src.frontend.models.dtos import (
    CertificateDTO,
    EventRegistrantDTO,
    NotificationDTO,
    RegistrationDTO,
    SummaryReportDTO,
    UserDTO,
)
from sgea.src.frontend.services.api_client import ApiError, SgeaApiClient
from sgea.src.frontend.viewmodels.auth_vm import AuthViewModel


class DashboardViewModel:
    def __init__(self, api: SgeaApiClient, auth_vm: AuthViewModel) -> None:
        self.api = api
        self.auth_vm = auth_vm
        st.session_state.setdefault("dash_error", None)
        st.session_state.setdefault("dash_toast", None)

    def pop_error(self) -> str | None:
        err = st.session_state.dash_error
        st.session_state.dash_error = None
        return err

    def pop_toast(self) -> str | None:
        msg = st.session_state.dash_toast
        st.session_state.dash_toast = None
        return msg

    def fetch_my_registrations(
        self, include_cancelled: bool = False
    ) -> list[RegistrationDTO]:
        try:
            return self.api.list_my_registrations(
                self.auth_vm.token, include_cancelled=include_cancelled
            )
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return []

    def cancel_registration(self, registration_id: str) -> bool:
        try:
            reg = self.api.cancel_registration(self.auth_vm.token, registration_id)
            st.session_state.dash_toast = (
                f"Inscrição em '{reg.event_title}' cancelada."
            )
            return True
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return False

    def fetch_event_registrations(
        self, event_id: str, include_cancelled: bool = False
    ) -> list[EventRegistrantDTO]:
        try:
            return self.api.list_event_registrations(
                self.auth_vm.token, event_id, include_cancelled=include_cancelled
            )
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return []

    def record_attendance(self, registration_id: str, attended: bool) -> bool:
        try:
            self.api.record_attendance(
                self.auth_vm.token, registration_id, attended
            )
            st.session_state.dash_toast = "Presença atualizada com sucesso!"
            return True
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return False

    def issue_certificate(self, registration_id: str) -> CertificateDTO | None:
        try:
            return self.api.issue_certificate(self.auth_vm.token, registration_id)
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return None

    def verify_certificate(self, certificate_code: str) -> CertificateDTO | None:
        try:
            return self.api.verify_certificate(certificate_code)
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return None

    def fetch_my_notifications(self) -> list[NotificationDTO]:
        try:
            return self.api.list_my_notifications(self.auth_vm.token)
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return []

    def fetch_summary_report(self) -> SummaryReportDTO | None:
        try:
            return self.api.get_summary_report(self.auth_vm.token)
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return None

    def fetch_users(self) -> list[UserDTO]:
        try:
            return self.api.list_users(self.auth_vm.token)
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return []

    def create_user(
        self, name: str, email: str, password: str, role: str
    ) -> bool:
        try:
            user = self.api.create_user_by_admin(
                self.auth_vm.token, name.strip(), email.strip(), password, role
            )
            st.session_state.dash_toast = (
                f"Usuário '{user.name}' ({user.role}) criado!"
            )
            return True
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return False

    def update_user_role(self, user_id: str, role: str) -> bool:
        try:
            self.api.update_user_role(self.auth_vm.token, user_id, role)
            st.session_state.dash_toast = "Perfil de acesso atualizado!"
            return True
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return False

    def update_user_status(self, user_id: str, is_active: bool) -> bool:
        try:
            self.api.update_user_status(self.auth_vm.token, user_id, is_active)
            st.session_state.dash_toast = "Status da conta atualizado!"
            return True
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return False

    def delete_user(self, user_id: str) -> bool:
        try:
            self.api.delete_user(self.auth_vm.token, user_id)
            st.session_state.dash_toast = "Usuário excluído com sucesso!"
            return True
        except ApiError as exc:
            st.session_state.dash_error = exc.detail
            return False
