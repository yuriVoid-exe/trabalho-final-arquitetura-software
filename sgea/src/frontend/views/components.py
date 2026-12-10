import json
from datetime import datetime
from html import escape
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
}

STATUS_LABELS = {
    "APPROVED": "Aprovado",
    "PENDING": "Pendente",
    "REJECTED": "Rejeitado",
    "CANCELLED": "Cancelado",
    "CONFIRMED": "Confirmada",
}

MONTHS_PT = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]

# Constelação decorativa do hero: cada nó representa um serviço da arquitetura.
_CONSTELLATION_SVG = """
<svg class="constellation" viewBox="0 0 260 130" fill="none" aria-hidden="true">
  <line x1="30" y1="95" x2="85" y2="40" style="animation-delay:.3s"/>
  <line x1="85" y1="40" x2="150" y2="70" style="animation-delay:.5s"/>
  <line x1="150" y1="70" x2="205" y2="25" style="animation-delay:.7s"/>
  <line x1="150" y1="70" x2="215" y2="105" style="animation-delay:.9s"/>
  <line x1="85" y1="40" x2="120" y2="110" style="animation-delay:1.1s"/>
  <circle cx="30"  cy="95"  r="5" fill="#a3e635" style="animation-delay:.2s"/>
  <circle cx="85"  cy="40"  r="6" fill="#22d3ee" style="animation-delay:.4s"/>
  <circle cx="150" cy="70"  r="8" fill="#7c5cff" style="animation-delay:.6s"/>
  <circle cx="205" cy="25"  r="5" fill="#fbbf24" style="animation-delay:.8s"/>
  <circle cx="215" cy="105" r="5" fill="#fb7185" style="animation-delay:1s"/>
  <circle cx="120" cy="110" r="4" fill="#67e8f9" style="animation-delay:1.2s"/>
</svg>
"""

_LOGO_SVG = """
<svg class="sgea-logo" viewBox="0 0 48 48" fill="none" aria-hidden="true">
  <defs>
    <linearGradient id="sgeaG" x1="0" y1="0" x2="48" y2="48">
      <stop offset="0" stop-color="#7c5cff"/><stop offset="1" stop-color="#22d3ee"/>
    </linearGradient>
  </defs>
  <circle cx="24" cy="24" r="9" fill="url(#sgeaG)"/>
  <g class="ring"><ellipse cx="24" cy="24" rx="20" ry="8" stroke="url(#sgeaG)" stroke-width="1.6" transform="rotate(-25 24 24)"/>
    <circle cx="42" cy="17" r="3" fill="#a3e635"/></g>
  <g class="ring-rev"><ellipse cx="24" cy="24" rx="20" ry="8" stroke="rgba(148,163,255,.55)" stroke-width="1.2" transform="rotate(35 24 24)"/>
    <circle cx="8" cy="33" r="2.4" fill="#fbbf24"/></g>
</svg>
"""


def esc(value: object) -> str:
    """Escapa conteúdo vindo da API antes de injetá-lo em st.html (evita XSS)."""
    return escape(str(value), quote=True)


def inject_motion_css() -> None:
    css_path = ASSETS_DIR / "styles.css"
    if not css_path.exists():
        st.warning(f"styles.css não encontrado em {css_path}")
        return
    css = css_path.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def format_iso_dt(iso_str: str) -> str:
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return iso_str


def render_brand() -> None:
    st.html(
        f"""
        <div class="sgea-brand">
            {_LOGO_SVG}
            <div>
                <div class="sgea-brand-name">SGEA</div>
                <div class="sgea-brand-tag">Eventos Acadêmicos</div>
            </div>
        </div>
        """
    )


def render_user_chip(name: str, email: str, role: str) -> None:
    initials = "".join(p[0] for p in name.split()[:2]).upper() or "?"
    st.html(
        f"""
        <div style="display:flex;align-items:center;gap:12px;margin:0.4rem 0 0.2rem;">
            <div class="sgea-avatar">{esc(initials)}</div>
            <div style="min-width:0;">
                <div style="font-weight:600;line-height:1.2;">{esc(name)}</div>
                <div style="font-size:0.75rem;color:#94a3c4;overflow:hidden;text-overflow:ellipsis;">{esc(email)}</div>
            </div>
        </div>
        <div style="margin-top:0.6rem;"><span class="sgea-badge sgea-badge-CONFIRMED">{esc(role)}</span></div>
        """
    )


def render_hero(
    title: str,
    subtitle: str,
    badge: str,
    chips: list[str] | None = None,
) -> None:
    chips_html = ""
    if chips:
        chips_html = (
            '<div class="sgea-hero-meta">'
            + "".join(f'<span class="sgea-chip">{esc(c)}</span>' for c in chips)
            + "</div>"
        )
    st.html(
        f"""
        <div class="sgea-hero">
            <span class="orb orb-a"></span><span class="orb orb-b"></span><span class="orb orb-c"></span>
            {_CONSTELLATION_SVG}
            <span class="sgea-badge sgea-badge-live" style="background:rgba(255,255,255,0.10);color:#e2e8f0;border:1px solid rgba(255,255,255,0.14);">
                {esc(badge)}
            </span>
            <h1>{esc(title)}</h1>
            <p>{esc(subtitle)}</p>
            {chips_html}
        </div>
        """
    )


def render_status_badge(status_code: str) -> str:
    label = STATUS_LABELS.get(status_code, status_code)
    return f'<span class="sgea-badge sgea-badge-{esc(status_code)}">{esc(label)}</span>'


def render_kpi_card(
    index: int,
    label: str,
    value: str | int,
    help_text: str = "",
    icon: str = "✦",
    accent: str = "#a5b4fc",
) -> None:
    with st.container(key=f"kpi_card_{index % 6}"):
        if isinstance(value, int):
            value_html = (
                f'<span class="sgea-kpi-value" style="--target:{value};--kpi-accent:{accent};"></span>'
            )
        else:
            value_html = (
                f'<span class="sgea-kpi-value" style="--kpi-accent:{accent};'
                f'counter-reset:none;-webkit-text-fill-color:currentColor;">{esc(value)}</span>'
            )
        st.html(
            f"""
            <span class="sgea-kpi-icon">{icon}</span>
            <div class="sgea-kpi-label" title="{esc(help_text)}">{esc(label)}</div>
            {value_html}
            """
        )


def render_lottie_success(key: str = "lottie_ok", height: int = 95) -> None:
    anim_path = ASSETS_DIR / "animations" / "success.json"
    if anim_path.exists():
        data = json.loads(anim_path.read_text(encoding="utf-8"))
        st_lottie(data, height=height, loop=False, key=key)


@st.dialog("🎓 Certificado Oficial SGEA", width="medium")
def show_certificate_dialog(cert: CertificateDTO) -> None:
    render_lottie_success(key=f"cert_anim_{cert.registration_id}", height=90)
    st.html(
        f"""
        <div class="sgea-certificate">
            <p style="margin:0;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.18em;color:#94a3c4;">
                Certificado de Participação Acadêmica
            </p>
            <h2 style="margin:0.6rem 0;font-size:1.8rem;">{esc(cert.user_name)}</h2>
            <p style="margin:0.4rem 0;color:#cbd5f5;">
                Participou com êxito do evento <strong>{esc(cert.event_title)}</strong>.
            </p>
            <p style="margin:0.3rem 0;font-size:0.82rem;color:#94a3c4;">
                Emitido em {esc(format_iso_dt(cert.issued_at))}
            </p>
            <div class="sgea-cert-code">{esc(cert.certificate_code)}</div>
        </div>
        """
    )


def render_event_card_body(event: EventDTO) -> None:
    type_label = EVENT_TYPE_LABELS.get(event.event_type, event.event_type)

    try:
        start = datetime.fromisoformat(event.start_time)
        month, day = MONTHS_PT[start.month - 1], f"{start.day:02d}"
    except ValueError:
        month, day = "---", "--"

    occupancy = event.occupied_seats / event.capacity if event.capacity > 0 else 0.0
    pct = round(min(1.0, occupancy) * 100)
    warn_cls = "sgea-occ-warn" if pct >= 85 else ""
    urgency = ""
    if 0 < event.available_seats <= 5:
        urgency = f'<span class="sgea-badge sgea-badge-urgent">Últimas {event.available_seats} vagas</span>'

    desc = (
        f'<div style="font-size:0.85rem;color:#94a3c4;margin:0.2rem 0 0.2rem;">{esc(event.description)}</div>'
        if event.description
        else ""
    )

    st.html(
        f"""
        <div class="sgea-ticket-head">
            <div class="sgea-date"><span class="m">{month}</span><span class="d">{day}</span></div>
            <div class="sgea-ticket-title">
                <div class="sgea-ticket-top">
                    <span class="type">{esc(type_label)}</span>
                    {render_status_badge(event.status)}
                </div>
                <h3>{esc(event.title)}</h3>
            </div>
        </div>
        {desc}
        <div class="sgea-meta">
            <span>📍 <b>{esc(event.location)}</b></span>
            <span>🕒 {esc(format_iso_dt(event.start_time))} → {esc(format_iso_dt(event.end_time))}</span>
        </div>
        <div class="sgea-occ {warn_cls}">
            <div class="sgea-occ-label">
                <span><b>{event.occupied_seats}</b>/{event.capacity} vagas ocupadas</span>
                <span>{urgency or f'{event.available_seats} disponíveis'}</span>
            </div>
            <div class="sgea-occ-track"><div class="sgea-occ-fill" style="--w:{pct}%;"></div></div>
        </div>
        """
    )
