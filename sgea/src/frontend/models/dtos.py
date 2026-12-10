from pydantic import BaseModel


class UserDTO(BaseModel):
    id: str
    name: str
    email: str
    role: str
    is_active: bool


class AuthSessionDTO(BaseModel):
    access_token: str
    user: UserDTO


class EventDTO(BaseModel):
    event_id: str
    title: str
    description: str
    event_type: str
    location: str
    start_time: str
    end_time: str
    capacity: int
    occupied_seats: int
    available_seats: int
    organizer_id: str
    status: str
    created_at: str
    workload_hours: int = 4
    issues_certificate: bool = True
    auto_reopen_seat: bool = True


class RegistrationDTO(BaseModel):
    registration_id: str
    event_id: str
    user_id: str
    user_name: str
    user_email: str = ""
    event_title: str
    status: str
    attendance_recorded: bool
    certificate_code: str
    created_at: str
    workload_hours: int = 4
    issues_certificate: bool = True
    is_external: bool = False


class EventRegistrantDTO(BaseModel):
    """Projeção LGPD (RNF-01): contém apenas o nome do inscrito."""

    registration_id: str
    event_id: str
    user_id: str
    user_name: str
    event_title: str
    status: str
    attendance_recorded: bool
    created_at: str


class OrchestratedRegistrationDTO(BaseModel):
    registration: RegistrationDTO
    notification_id: str
    notification_status: str


class CertificateDTO(BaseModel):
    registration_id: str
    event_id: str
    event_title: str
    user_id: str
    user_name: str
    certificate_code: str
    issued_at: str
    workload_hours: int = 4


class NotificationDTO(BaseModel):
    notification_id: str
    recipient_id: str
    recipient_email: str
    subject: str
    message: str
    channel: str
    status: str
    source_system: str
    created_at: str


class SummaryReportDTO(BaseModel):
    total_events: int
    pending_events: int
    approved_events: int
    rejected_events: int
    total_capacity: int
    total_occupied_seats: int
    total_registrations: int
    confirmed_registrations: int
    cancelled_registrations: int
    total_attendances: int
    certificates_issued: int
    external_participants: int = 0
