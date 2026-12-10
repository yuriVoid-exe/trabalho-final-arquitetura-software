import json
from datetime import datetime
from pathlib import Path

import streamlit as st
from streamlit_lottie import st_lottie

from sgea.src.frontend.models.dtos import CertificateDTO, EventDTO

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

EVENT_TYPE_LABELS = {
    "ACADEMIC_WEEK": "Semana Acadêmica",
    "LECTURE": "Palestra",
    "MINICOURSE": "Minicurso",
    "WORKSHOP": "Workshop",
    "SPORTS": "Esportivo (Jogos / JIFENMG)",
}

STATUS_LABELS = {
    "APPROVED": "Aprovado",
    "PENDING": "Pendente",
    "REJECTED": "Rejeitado",
    "CANCELLED": "Cancelado",
    "CONFIRMED": "Confirmada",
}


def inject_motion_css() -> None:
    css_path = ASSETS_DIR / "styles.css"
    if css_path.exists():
        st.html(f"<style>{css_path.read_text(encoding='utf-8')}</style>")


def format_iso_dt(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return iso_str


def render_hero(title: str, subtitle: str, badge: str) -> None:
    st.html(
        f"""
        <div class="sgea-hero">
            <span class="sgea-badge sgea-badge-live" style="background:rgba(255,255,255,0.14);color:#e2e8f0;margin-bottom:0.55rem;">
                {badge}
            </span>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """
    )


def render_status_badge(status_code: str) -> str:
    label = STATUS_LABELS.get(status_code, status_code)
    return f'<span class="sgea-badge sgea-badge-{status_code}">{label}</span>'


def render_kpi_card(index: int, label: str, value: str | int, help_text: str = "") -> None:
    with st.container(key=f"kpi_card_{index % 6}"):
        st.metric(label=label, value=value, help=help_text or None)


def render_lottie_success(key: str = "lottie_ok", height: int = 95) -> None:
    anim_path = ASSETS_DIR / "animations" / "success.json"
    if anim_path.exists():
        data = json.loads(anim_path.read_text(encoding="utf-8"))
        st_lottie(data, height=height, loop=False, key=key)


def render_certificate_card(cert: CertificateDTO) -> None:
    st.html(
        f"""
        <div class="sgea-certificate">
            <p style="margin:0;font-size:0.85rem;text-transform:uppercase;letter-spacing:0.08em;color:#64748b;">
                Certificado de Participação Acadêmica • IFNMG Janaúba
            </p>
            <h2 style="margin:0.5rem 0;">{cert.user_name}</h2>
            <p style="margin:0.4rem 0;">
                Participou com êxito de <strong>{cert.event_title}</strong>
                ({cert.workload_hours}h).
            </p>
            <p style="margin:0.3rem 0;font-size:0.85rem;color:#64748b;">
                Emitido em {format_iso_dt(cert.issued_at)}
            </p>
            <div class="sgea-cert-code">{cert.certificate_code}</div>
        </div>
        """
    )


@st.dialog("🎓 Certificado Oficial SGEA", width="medium")
def show_certificate_dialog(cert: CertificateDTO) -> None:
    render_lottie_success(key=f"cert_anim_{cert.registration_id}", height=90)
    render_certificate_card(cert)


def render_event_card_body(event: EventDTO) -> None:
    type_label = EVENT_TYPE_LABELS.get(event.event_type, event.event_type)
    cert_tag = f"{event.workload_hours}h • Com certificado" if event.issues_certificate else "Sem certificado"
    reopen_tag = "" if event.auto_reopen_seat else " • Remanejamento manual"
    st.html(
        f"""
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:0.4rem;">
            <span style="font-size:0.78rem;font-weight:600;color:#3b82f6;">{type_label}</span>
            {render_status_badge(event.status)}
        </div>
        <h3 style="margin:0 0 0.35rem 0;font-size:1.1rem;">{event.title}</h3>
        """
    )
    if event.description:
        st.caption(event.description)

    # RF-02: destaque claro de local e horário para apoio aos alunos de ônibus escolar
    st.markdown(f":material/location_on: **Local:** {event.location}")
    st.markdown(
        f":material/schedule: **Horário:** {format_iso_dt(event.start_time)} → {format_iso_dt(event.end_time)}"
    )
    st.caption(f":material/workspace_premium: {cert_tag}{reopen_tag}")

    occupancy = event.occupied_seats / event.capacity if event.capacity > 0 else 0.0
    st.progress(
        min(1.0, occupancy),
        text=f"Vagas: {event.occupied_seats}/{event.capacity} ({event.available_seats} disponíveis)",
    )
