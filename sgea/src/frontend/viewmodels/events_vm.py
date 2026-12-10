import streamlit as st

from sgea.src.frontend.models.dtos import EventDTO, OrchestratedRegistrationDTO
from sgea.src.frontend.services.api_client import ApiError, SgeaApiClient
from sgea.src.frontend.viewmodels.auth_vm import AuthViewModel


class EventsViewModel:
    def __init__(self, api: SgeaApiClient, auth_vm: AuthViewModel) -> None:
        self.api = api
        self.auth_vm = auth_vm
        st.session_state.setdefault("events_error", None)
        st.session_state.setdefault("events_toast", None)
        st.session_state.setdefault("last_enrollment", None)

    @property
    def error_message(self) -> str | None:
        return st.session_state.events_error

    def pop_error(self) -> str | None:
        err = st.session_state.events_error
        st.session_state.events_error = None
        return err

    def pop_toast(self) -> str | None:
        msg = st.session_state.events_toast
        st.session_state.events_toast = None
        return msg

    def pop_last_enrollment(self) -> OrchestratedRegistrationDTO | None:
        item = st.session_state.last_enrollment
        st.session_state.last_enrollment = None
        return item

    def fetch_events(
        self,
        status_filter: str | None = None,
        event_type: str | None = None,
        only_mine: bool = False,
    ) -> list[EventDTO]:
        try:
            return self.api.list_events(
                self.auth_vm.token,
                status_filter=status_filter,
                event_type=event_type,
                only_mine=only_mine,
            )
        except ApiError as exc:
            st.session_state.events_error = exc.detail
            return []

    def create_event(
        self,
        title: str,
        description: str,
        event_type: str,
        location: str,
        start_time: str,
        end_time: str,
        capacity: int,
        workload_hours: int = 4,
        issues_certificate: bool = True,
        auto_reopen_seat: bool = True,
    ) -> bool:
        try:
            ev = self.api.create_event(
                self.auth_vm.token,
                title=title,
                description=description,
                event_type=event_type,
                location=location,
                start_time=start_time,
                end_time=end_time,
                capacity=capacity,
                workload_hours=workload_hours,
                issues_certificate=issues_certificate,
                auto_reopen_seat=auto_reopen_seat,
            )
            st.session_state.events_toast = (
                f"Evento '{ev.title}' submetido para aprovação!"
            )
            return True
        except ApiError as exc:
            st.session_state.events_error = exc.detail
            return False

    def update_event(
        self,
        event_id: str,
        title: str,
        description: str,
        event_type: str,
        location: str,
        start_time: str,
        end_time: str,
        capacity: int,
        workload_hours: int = 4,
        issues_certificate: bool = True,
        auto_reopen_seat: bool = True,
    ) -> bool:
        try:
            ev = self.api.update_event(
                self.auth_vm.token,
                event_id=event_id,
                title=title,
                description=description,
                event_type=event_type,
                location=location,
                start_time=start_time,
                end_time=end_time,
                capacity=capacity,
                workload_hours=workload_hours,
                issues_certificate=issues_certificate,
                auto_reopen_seat=auto_reopen_seat,
            )
            st.session_state.events_toast = f"Evento '{ev.title}' atualizado!"
            return True
        except ApiError as exc:
            st.session_state.events_error = exc.detail
            return False

    def review_event(self, event_id: str, approve: bool) -> bool:
        try:
            ev = self.api.review_event(self.auth_vm.token, event_id, approve)
            label = "aprovado" if approve else "rejeitado"
            st.session_state.events_toast = f"Evento '{ev.title}' foi {label}."
            return True
        except ApiError as exc:
            st.session_state.events_error = exc.detail
            return False

    def enroll(self, event_id: str, is_external: bool = False) -> bool:
        try:
            res = self.api.register_in_event(
                self.auth_vm.token, event_id, is_external=is_external
            )
            st.session_state.last_enrollment = res
            st.session_state.events_toast = (
                f"Inscrição confirmada em '{res.registration.event_title}'!"
            )
            return True
        except ApiError as exc:
            st.session_state.events_error = exc.detail
            return False
