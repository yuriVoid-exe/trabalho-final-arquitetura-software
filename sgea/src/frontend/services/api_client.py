import os
from typing import Any

import httpx

from sgea.src.frontend.models.dtos import (
    AuthSessionDTO,
    CertificateDTO,
    EventDTO,
    EventRegistrantDTO,
    NotificationDTO,
    OrchestratedRegistrationDTO,
    RegistrationDTO,
    SummaryReportDTO,
    UserDTO,
)


class ApiError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"[{status_code}] {detail}")


class SgeaApiClient:
    def __init__(
        self,
        auth_base_url: str | None = None,
        orchestrator_base_url: str | None = None,
    ) -> None:
        self.auth_base_url = (
            auth_base_url or os.getenv("AUTH_SERVICE_URL", "http://localhost:8001")
        ).rstrip("/")
        self.orchestrator_base_url = (
            orchestrator_base_url
            or os.getenv("ORCHESTRATOR_URL", "http://localhost:8000")
        ).rstrip("/")

    def _request(
        self,
        method: str,
        url: str,
        token: str | None = None,
        json: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> Any:
        headers = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.request(
                    method=method,
                    url=url,
                    headers=headers,
                    json=json,
                    params=params,
                )
        except httpx.RequestError as exc:
            raise ApiError(
                503,
                f"Não foi possível conectar ao servidor ({exc.request.url.host}).",
            ) from exc

        if resp.status_code >= 400:
            try:
                detail = resp.json().get("detail", resp.text)
            except Exception:
                detail = resp.text or "Erro inesperado na API."
            raise ApiError(resp.status_code, str(detail))

        return resp.json()

    # --- Auth SOA (:8001) ---
    def login(self, email: str, password: str) -> AuthSessionDTO:
        data = self._request(
            "POST",
            f"{self.auth_base_url}/auth/login",
            json={"email": email, "password": password},
        )
        return AuthSessionDTO.model_validate(data)

    def register_participant(
        self, name: str, email: str, password: str
    ) -> UserDTO:
        data = self._request(
            "POST",
            f"{self.auth_base_url}/auth/register",
            json={"name": name, "email": email, "password": password},
        )
        return UserDTO.model_validate(data)

    def list_users(self, token: str) -> list[UserDTO]:
        data = self._request("GET", f"{self.auth_base_url}/users", token=token)
        return [UserDTO.model_validate(item) for item in data]

    def create_user_by_admin(
        self, token: str, name: str, email: str, password: str, role: str
    ) -> UserDTO:
        data = self._request(
            "POST",
            f"{self.auth_base_url}/users",
            token=token,
            json={"name": name, "email": email, "password": password, "role": role},
        )
        return UserDTO.model_validate(data)

    def update_user_role(self, token: str, user_id: str, role: str) -> UserDTO:
        data = self._request(
            "PATCH",
            f"{self.auth_base_url}/users/{user_id}/role",
            token=token,
            json={"role": role},
        )
        return UserDTO.model_validate(data)

    def update_user_status(
        self, token: str, user_id: str, is_active: bool
    ) -> UserDTO:
        data = self._request(
            "PATCH",
            f"{self.auth_base_url}/users/{user_id}/status",
            token=token,
            json={"is_active": is_active},
        )
        return UserDTO.model_validate(data)


    def delete_user(self, token: str, user_id: str) -> dict:
        return self._request(
            "DELETE",
            f"{self.auth_base_url}/users/{user_id}",
            token=token,
        )

    # --- Orquestrador (:8000) ---
    def list_events(
        self,
        token: str,
        status_filter: str | None = None,
        event_type: str | None = None,
        only_mine: bool = False,
    ) -> list[EventDTO]:
        params: dict[str, Any] = {"only_mine": only_mine}
        if status_filter:
            params["status"] = status_filter
        if event_type:
            params["event_type"] = event_type
        data = self._request(
            "GET",
            f"{self.orchestrator_base_url}/api/v1/events",
            token=token,
            params=params,
        )
        return [EventDTO.model_validate(item) for item in data]

    def create_event(
        self,
        token: str,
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
    ) -> EventDTO:
        data = self._request(
            "POST",
            f"{self.orchestrator_base_url}/api/v1/events",
            token=token,
            json={
                "title": title,
                "description": description,
                "event_type": event_type,
                "location": location,
                "start_time": start_time,
                "end_time": end_time,
                "capacity": capacity,
                "workload_hours": workload_hours,
                "issues_certificate": issues_certificate,
                "auto_reopen_seat": auto_reopen_seat,
            },
        )
        return EventDTO.model_validate(data)

    def update_event(
        self,
        token: str,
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
    ) -> EventDTO:
        data = self._request(
            "PUT",
            f"{self.orchestrator_base_url}/api/v1/events/{event_id}",
            token=token,
            json={
                "title": title,
                "description": description,
                "event_type": event_type,
                "location": location,
                "start_time": start_time,
                "end_time": end_time,
                "capacity": capacity,
                "workload_hours": workload_hours,
                "issues_certificate": issues_certificate,
                "auto_reopen_seat": auto_reopen_seat,
            },
        )
        return EventDTO.model_validate(data)

    def review_event(self, token: str, event_id: str, approve: bool) -> EventDTO:
        data = self._request(
            "PATCH",
            f"{self.orchestrator_base_url}/api/v1/events/{event_id}/review",
            token=token,
            json={"approve": approve},
        )
        return EventDTO.model_validate(data)

    def register_in_event(
        self, token: str, event_id: str, is_external: bool = False
    ) -> OrchestratedRegistrationDTO:
        data = self._request(
            "POST",
            f"{self.orchestrator_base_url}/api/v1/registrations",
            token=token,
            json={"event_id": event_id, "is_external": is_external},
        )
        return OrchestratedRegistrationDTO.model_validate(data)

    def list_my_registrations(
        self, token: str, include_cancelled: bool = False
    ) -> list[RegistrationDTO]:
        data = self._request(
            "GET",
            f"{self.orchestrator_base_url}/api/v1/registrations/me",
            token=token,
            params={"include_cancelled": include_cancelled},
        )
        return [RegistrationDTO.model_validate(item) for item in data]

    def cancel_registration(
        self, token: str, registration_id: str
    ) -> RegistrationDTO:
        data = self._request(
            "DELETE",
            f"{self.orchestrator_base_url}/api/v1/registrations/{registration_id}",
            token=token,
        )
        return RegistrationDTO.model_validate(data)

    def list_event_registrations(
        self, token: str, event_id: str, include_cancelled: bool = False
    ) -> list[EventRegistrantDTO]:
        data = self._request(
            "GET",
            f"{self.orchestrator_base_url}/api/v1/events/{event_id}/registrations",
            token=token,
            params={"include_cancelled": include_cancelled},
        )
        return [EventRegistrantDTO.model_validate(item) for item in data]

    def record_attendance(
        self, token: str, registration_id: str, attended: bool
    ) -> EventRegistrantDTO:
        data = self._request(
            "PATCH",
            f"{self.orchestrator_base_url}/api/v1/registrations/{registration_id}/attendance",
            token=token,
            json={"attended": attended},
        )
        return EventRegistrantDTO.model_validate(data)

    def issue_certificate(
        self, token: str, registration_id: str
    ) -> CertificateDTO:
        data = self._request(
            "GET",
            f"{self.orchestrator_base_url}/api/v1/registrations/{registration_id}/certificate",
            token=token,
        )
        return CertificateDTO.model_validate(data)

    def verify_certificate(self, certificate_code: str) -> CertificateDTO:
        data = self._request(
            "GET",
            f"{self.orchestrator_base_url}/api/v1/certificates/verify/{certificate_code.strip()}",
        )
        return CertificateDTO.model_validate(data)

    def list_my_notifications(self, token: str) -> list[NotificationDTO]:
        data = self._request(
            "GET",
            f"{self.orchestrator_base_url}/api/v1/notifications/me",
            token=token,
        )
        return [NotificationDTO.model_validate(item) for item in data]

    def get_summary_report(self, token: str) -> SummaryReportDTO:
        data = self._request(
            "GET",
            f"{self.orchestrator_base_url}/api/v1/reports/summary",
            token=token,
        )
        return SummaryReportDTO.model_validate(data)
