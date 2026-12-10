import base64
import json
from datetime import datetime
from pathlib import Path

import streamlit as st
from streamlit_lottie import st_lottie

from sgea.src.frontend.models.dtos import CertificateDTO, EventDTO

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
LOGO_PATH = ASSETS_DIR / "logo_ifnmg_janauba.png"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}

EVENT_TYPE_LABELS = {
    "ACADEMIC_WEEK": "Semana Acadêmica",
    "LECTURE": "Palestra",
    "MINICOURSE": "Minicurso",
    "WORKSHOP": "Oficina / Workshop",
    "SPORTS": "Esportes (Interclasses / JIFENMG)",
}

THEMATIC_AXIS = {
    "ACADEMIC_WEEK": ("Ensino, Pesquisa & Agro", "#3ddc6b", "🌱", ("#0a2f1d", "#12673d")),
    "LECTURE": ("Palestra · Extensão", "#5b8def", "🎤", ("#102447", "#1e478f")),
    "MINICOURSE": ("Minicurso · Tecnologia", "#b07cf5", "💻", ("#2a1747", "#5a2f8f")),
    "WORKSHOP": ("Oficina · Prática", "#f5b942", "🛠️", ("#3b2a0c", "#7a5614")),
    "SPORTS": ("Esporte · Integração", "#2dd4bf", "⚽", ("#0a2f2b", "#12675d")),
}

MONTH_PT = {
    1: "JAN", 2: "FEV", 3: "MAR", 4: "ABR", 5: "MAI", 6: "JUN",
    7: "JUL", 8: "AGO", 9: "SET", 10: "OUT", 11: "NOV", 12: "DEZ",
}

VIDEO_HTML_CSS = """
<div class="bg">
  <div class="poster d" style="background-image:url(/app/static/hero_desktop_poster.jpg)"></div>
  <video autoplay muted loop playsinline preload="auto" poster="/app/static/hero_desktop_poster.jpg">
    <source src="/app/static/hero_desktop.mp4" type="video/mp4">
  </video>
</div>
<div class="shade"></div>
"""

VIDEO_HTML_JS = """
<div class="bg">
  <div class="poster d" style="background-image:url(/app/static/hero_desktop_poster.jpg)"></div>
  <video id="bgv" autoplay muted loop playsinline></video>
</div>
<div class="shade"></div>
<script>
(function () {
  var v = document.getElementById('bgv'); if (!v) return;
  var mq = window.matchMedia('(max-width: 768px), (orientation: portrait) and (max-width: 1024px)');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function pick() {
    var k = mq.matches ? 'mobile' : 'desktop';
    if (v.dataset.k === k) return;
    v.dataset.k = k;
    v.poster = '/app/static/hero_' + k + '_poster.jpg';
    if (reduce) return;
    v.src = '/app/static/hero_' + k + '.mp4';
    v.play().catch(function () {});
  }
  pick();
  mq.addEventListener('change', pick);
})();
</script>
"""


def inject_motion_css() -> None:
    css_path = ASSETS_DIR / "styles.css"
    if css_path.exists():
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


def render_video_background() -> None:
    if (STATIC_DIR / "hero_desktop.mp4").exists():
        try:
            st.html(VIDEO_HTML_JS, unsafe_allow_javascript=True)
        except TypeError:
            st.markdown(VIDEO_HTML_CSS, unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="bg"></div><div class="shade"></div>',
            unsafe_allow_html=True,
        )


@st.cache_data(show_spinner=False)
def get_data_uri(path_str: str) -> str:
    p = Path(path_str)
    if not p.exists():
        return ""
    ext = p.suffix.lower().lstrip(".")
    mime = "jpeg" if ext == "jpg" else ext
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:image/{mime};base64,{b64}"


def get_logo_uri() -> str:
    return get_data_uri(str(LOGO_PATH))


def _find_asset_by_keywords(keywords: tuple[str, ...]) -> Path | None:
    if not ASSETS_DIR.exists():
        return None
    candidates = [
        p
        for p in ASSETS_DIR.rglob("*")
        if p.is_file()
        and p.suffix.lower() in IMAGE_EXTS
        and p.name != LOGO_PATH.name
    ]
    for p in sorted(candidates):
        stem = p.stem.lower()
        if any(k in stem for k in keywords):
            return p
    return None


def resolve_event_cover_uri(event: EventDTO) -> str:
    title = event.title.lower()
    path: Path | None = None
    if "robót" in title or "robot" in title:
        path = _find_asset_by_keywords(("robot", "oficina"))
    elif "soa" in title or "grpc" in title:
        path = _find_asset_by_keywords(("soa", "grpc", "arquitetura"))
    elif "agricultura" in title or "precis" in title or "agro" in title:
        path = _find_asset_by_keywords(("agricultura", "precisao", "agro"))
    elif "semiárido" in title or "semiarido" in title or "extens" in title or event.event_type == "LECTURE":
        path = _find_asset_by_keywords(("palestra", "semiarid", "extens"))
    elif "futsal" in title or "interclass" in title or event.event_type == "SPORTS":
        path = _find_asset_by_keywords(("futsal", "jogos", "interclass", "esport"))
    elif event.event_type == "ACADEMIC_WEEK" or "semana" in title:
        path = _find_asset_by_keywords(("semana", "cosmos", "abertura", "banner"))
    return get_data_uri(str(path)) if path else ""


def format_iso_dt(iso_str: str) -> str:
    try:
        return datetime.fromisoformat(iso_str).strftime("%d/%m/%Y · %H:%M")
    except ValueError:
        return iso_str


def format_time_only(iso_str: str) -> str:
    try:
        return datetime.fromisoformat(iso_str).strftime("%H:%M")
    except ValueError:
        return iso_str


def render_top_navbar(user_name: str, role: str) -> None:
    logo_uri = get_logo_uri()
    logo_html = (
        f'<div class="logo"><img src="{logo_uri}" alt="IFNMG Campus Janaúba"></div>'
        if logo_uri
        else '<div class="logo"><b style="color:#2F9E41;">IFNMG Janaúba</b></div>'
    )
    role_pt = {
        "PARTICIPANT": "Participante",
        "ORGANIZER": "Organizador",
        "ADMIN": "Administrador",
    }.get(role, role)

    st.markdown(
        f"""
        <div class="glass top a1">
          {logo_html}
          <div class="mid">
            <b>🎓 SGEA · Eventos Acadêmicos</b>
            <span>Tecnologia Solar &amp; Raízes Gorutubanas · IFNMG Campus Janaúba</span>
          </div>
          <div class="me">
            <b>{user_name}</b>
            <span class="badge">🛡️ {role_pt}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_solar_hero(
    title_prefix: str, title_em: str, subtitle: str, badge_text: str
) -> None:
    st.markdown(
        f"""
        <div class="glass hero a2">
          <span class="chip"><i></i>{badge_text}</span>
          <h1>{title_prefix} <em>{title_em}</em></h1>
          <p>{subtitle}</p>
        </div>
        <div style="height:1rem"></div>
        """,
        unsafe_allow_html=True,
    )


def render_metrics_grid(items: list[tuple[str, str | int, str]]) -> None:
    cls = "metrics metrics-4 a3" if len(items) == 4 else "metrics a3"
    cards = "".join(
        f'<div class="glass metric"><span class="ic">{ico}</span><small>{rot}</small><strong>{val}</strong></div>'
        for rot, val, ico in items
    )
    st.markdown(f'<div class="{cls}">{cards}</div>', unsafe_allow_html=True)


def render_lottie_success(key: str = "lottie_ok", height: int = 85) -> None:
    anim_path = ASSETS_DIR / "animations" / "success.json"
    if anim_path.exists():
        data = json.loads(anim_path.read_text(encoding="utf-8"))
        st_lottie(data, height=height, loop=False, key=key)


def render_certificate_card(cert: CertificateDTO) -> None:
    logo_uri = get_logo_uri()
    logo_html = (
        f'<div style="background:#FFFFFF;padding:8px 16px;display:inline-block;border-radius:10px;margin-bottom:8px;">'
        f'<img src="{logo_uri}" alt="IFNMG Campus Janaúba" style="height:54px;width:auto;">'
        f"</div>"
        if logo_uri
        else '<div style="font-weight:800;color:#2F9E41;">IFNMG · Campus Janaúba</div>'
    )
    st.markdown(
        f"""
        <div class="sgea-certificate">
            {logo_html}
            <div style="font-size:0.75rem;font-weight:700;color:#2F9E41;letter-spacing:0.08em;text-transform:uppercase;">
                Certificado Oficial de Participação Acadêmica
            </div>
            <h2 style="margin:0.6rem 0 0.35rem 0;font-size:1.35rem;">{cert.user_name}</h2>
            <p style="margin:0.35rem 0;">
                Participou com êxito da atividade <strong>{cert.event_title}</strong>,
                com carga horária total de <strong>{cert.workload_hours} horas</strong>.
            </p>
            <p style="margin:0.35rem 0;font-size:0.82rem;color:#64748B !important;">
                Emitido em {format_iso_dt(cert.issued_at)}
            </p>
            <div class="sgea-cert-code">{cert.certificate_code}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.dialog("🎓 Certificado Oficial IFNMG", width="medium")
def show_certificate_dialog(cert: CertificateDTO) -> None:
    st.markdown(
        '<div style="text-align:center;margin-bottom:0.75rem;">'
        '<span style="display:inline-flex;align-items:center;gap:6px;padding:0.32rem 0.9rem;border-radius:999px;background:rgba(94,224,138,0.18);color:#5ee08a;font-size:0.82rem;font-weight:700;border:1px solid rgba(94,224,138,0.35);">'
        "✅ Certificado Autêntico Emitido"
        "</span></div>",
        unsafe_allow_html=True,
    )
    render_certificate_card(cert)


def render_event_card_body(event: EventDTO) -> None:
    axis_name, cor, icone, (g1, g2) = THEMATIC_AXIS.get(
        event.event_type, ("Evento Acadêmico", "#3ddc6b", "🎓", ("#0a2f1d", "#12673d"))
    )
    type_label = EVENT_TYPE_LABELS.get(event.event_type, event.event_type)

    cover_uri = resolve_event_cover_uri(event)
    if cover_uri:
        banner_html = (
            f'<div class="banner photo">'
            f'<div class="bgb" style="background-image:url({cover_uri})"></div>'
            f'<img src="{cover_uri}" alt="{event.title}">'
            f"</div>"
        )
    else:
        banner_html = (
            f'<div class="banner" style="background:linear-gradient(135deg,{g1},{g2})">{icone}</div>'
        )

    try:
        dt_start = datetime.fromisoformat(event.start_time)
        day_str = f"{dt_start.day:02d}"
        mon_str = MONTH_PT.get(dt_start.month, "EVT")
    except ValueError:
        day_str, mon_str = "--", "EVT"

    pct = round(100 * event.occupied_seats / event.capacity) if event.capacity > 0 else 0
    if event.status == "APPROVED":
        if event.available_seats == 0:
            status_html = '<span class="status-danger">Lotado</span>'
        elif pct >= 80:
            status_html = '<span class="status-warn">Últimas vagas</span>'
        else:
            status_html = '<span class="status-ok">✔ Aprovado</span>'
    elif event.status == "PENDING":
        status_html = '<span class="status-warn">⏳ Pendente</span>'
    else:
        status_html = f'<span class="status-danger">{event.status}</span>'

    cert_txt = (
        f"🎓 Certificado · {event.workload_hours}h"
        if event.issues_certificate
        else "🏅 Sem certificado"
    )

    st.markdown(
        f"""
        {banner_html}
        <div class="ev-top">
          <span class="ev-chip" style="color:{cor};background:{cor}1f;border:1px solid {cor}55">
            {icone} {axis_name} · {type_label}
          </span>
          {status_html}
        </div>
        <div class="ev-head">
          <div class="date"><b>{day_str}</b><span>{mon_str}</span></div>
          <div>
            <p class="ev-title">{event.title}</p>
            <div class="ev-sub">{cert_txt}</div>
          </div>
        </div>
        <div class="ev-meta">
          <span>🕒 {format_iso_dt(event.start_time)} – {format_time_only(event.end_time)}</span>
          <span>📍 {event.location}</span>
        </div>
        <div class="bar-l">
          <span><b>{event.occupied_seats}</b> / {event.capacity} inscritos</span>
          <span>{pct}%</span>
        </div>
        <div class="bar"><i style="width:{min(100, pct)}%;background:linear-gradient(90deg,{cor},{cor}aa)"></i></div>
        <div style="height:0.75rem"></div>
        """,
        unsafe_allow_html=True,
    )
