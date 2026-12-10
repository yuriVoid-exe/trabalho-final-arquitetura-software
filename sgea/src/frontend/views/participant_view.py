import streamlit as st

from sgea.src.frontend.models.dtos import EventDTO
from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.viewmodels.events_vm import EventsViewModel
from sgea.src.frontend.views.components import (
    EVENT_TYPE_LABELS,
    THEMATIC_AXIS,
    format_iso_dt,
    render_event_card_body,
    render_solar_hero,
    show_certificate_dialog,
)


@st.dialog("📌 Detalhes da Atividade", width="medium")
def _event_details_dialog(
    event: EventDTO, events_vm: EventsViewModel, is_external: bool
) -> None:
    axis_name, cor, axis_icon, _ = THEMATIC_AXIS.get(
        event.event_type, ("Acadêmico", "#3ddc6b", "🎓", ("#0a2f1d", "#12673d"))
    )
    st.markdown(
        f'<span class="ev-chip" style="color:{cor};background:{cor}1f;border:1px solid {cor}55">'
        f"{axis_icon} {axis_name}</span>",
        unsafe_allow_html=True,
    )
    st.markdown(f"### {event.title}")
    if event.description:
        st.write(event.description)

    c1, c2 = st.columns(2)
    c1.markdown(f":material/location_on: **Local:**\n{event.location}")
    c2.markdown(
        f":material/schedule: **Data e Horário:**\n"
        f"{format_iso_dt(event.start_time)} até {format_iso_dt(event.end_time)}"
    )
    c3, c4 = st.columns(2)
    c3.metric("Vagas Disponíveis", f"{event.available_seats} / {event.capacity}")
    c4.metric(
        "Certificação",
        f"{event.workload_hours} horas" if event.issues_certificate else "Sem certificado",
    )

    if not event.auto_reopen_seat:
        st.info(
            "Em caso de desistência, a vaga é remanejada manualmente pela coordenação.",
            icon=":material/info:",
        )

    if st.button(
        "Garantir Minha Vaga" if event.available_seats > 0 else "Evento Lotado",
        key=f"dlg_enroll_{event.event_id}",
        type="primary",
        icon=":material/how_to_reg:",
        disabled=event.available_seats <= 0,
        width="stretch",
    ):
        events_vm.enroll(event.event_id, is_external=is_external)
        st.rerun()


@st.dialog("Cancelar Inscrição", width="small")
def _confirm_cancel_dialog(
    registration_id: str, event_title: str, dash_vm: DashboardViewModel
) -> None:
    st.warning(
        f"Tem certeza que deseja cancelar sua inscrição em **{event_title}**?",
        icon=":material/warning:",
    )
    c1, c2 = st.columns(2)
    if c1.button("Manter Vaga", width="stretch"):
        st.rerun()
    if c2.button(
        "Confirmar Cancelamento",
        type="primary",
        icon=":material/cancel:",
        width="stretch",
    ):
        dash_vm.cancel_registration(registration_id)
        st.rerun()


@st.fragment
def _explore_events_fragment(events_vm: EventsViewModel) -> None:
    axis_filter = (
        st.segmented_control(
            "Eixo Temático",
            options=["ALL", "ACADEMIC_WEEK", "MINICOURSE", "WORKSHOP", "LECTURE", "SPORTS"],
            default="ALL",
            format_func=lambda k: "Todos os Eixos" if k == "ALL" else EVENT_TYPE_LABELS[k],
            key="part_axis_seg",
            label_visibility="collapsed",
        )
        or "ALL"
    )

    col_s, col_ext = st.columns([2.6, 1.1], vertical_alignment="bottom")
    search_term = col_s.text_input(
        "Buscar na programação",
        placeholder="Pesquise por título, minicurso, Ginásio, Sindicato Rural...",
        key="part_search",
    )
    is_external = col_ext.toggle(
        "Visitante externo / comunidade",
        value=False,
        key="part_is_external",
        help="Ative caso seja visitante de escola externa ou comunidade.",
    )

    events = events_vm.fetch_events(
        event_type=None if axis_filter == "ALL" else axis_filter
    )
    if search_term.strip():
        q = search_term.strip().lower()
        events = [
            e for e in events if q in e.title.lower() or q in e.location.lower()
        ]

    if err := events_vm.pop_error():
        st.error(err, icon=":material/error:")
    if toast := events_vm.pop_toast():
        st.toast(toast, icon=":material/check_circle:")

    if last_enroll := events_vm.pop_last_enrollment():
        st.success(
            f"✅ Inscrição confirmada em **{last_enroll.registration.event_title}**! "
            "Confirmação registrada e ingresso disponível na aba *Meus Ingressos*.",
            icon=":material/check_circle:",
        )

    if not events:
        st.info(
            "Nenhuma atividade aprovada encontrada para esse filtro.",
            icon=":material/event_busy:",
        )
        return

    cols = None
    for idx, ev in enumerate(events):
        if idx % 2 == 0:
            cols = st.columns(2, gap="medium")
        with cols[idx % 2]:
            with st.container(key=f"ev_part_{ev.event_id}"):
                render_event_card_body(ev)
                b_det, b_ins = st.columns([1, 1.35])
                if b_det.button(
                    "Detalhes",
                    key=f"btn_det_{ev.event_id}",
                    icon=":material/visibility:",
                    width="stretch",
                ):
                    _event_details_dialog(ev, events_vm, is_external)
                if b_ins.button(
                    "Inscrever-se" if ev.available_seats > 0 else "Lotado",
                    key=f"btn_enroll_{ev.event_id}",
                    type="primary",
                    icon=":material/how_to_reg:",
                    disabled=ev.available_seats <= 0,
                    width="stretch",
                ):
                    events_vm.enroll(ev.event_id, is_external=is_external)
                    st.rerun()


@st.fragment
def _my_tickets_fragment(dash_vm: DashboardViewModel) -> None:
    include_cancelled = st.toggle(
        "Mostrar ingressos cancelados", value=False, key="part_show_cancelled"
    )
    regs = dash_vm.fetch_my_registrations(include_cancelled=include_cancelled)

    if err := dash_vm.pop_error():
        st.error(err, icon=":material/error:")
    if toast := dash_vm.pop_toast():
        st.toast(toast, icon=":material/check_circle:")

    if not regs:
        st.info(
            "Você ainda não garantiu vaga em nenhuma atividade. Explore a programação!",
            icon=":material/confirmation_number:",
        )
        return

    for reg in regs:
        ticket_cls = "ticket-row" if reg.status == "CONFIRMED" else "ticket-row cancelled"
        status_pill = (
            '<span class="status-ok">✔ Confirmado</span>'
            if reg.status == "CONFIRMED"
            else '<span class="status-danger">Cancelado</span>'
        )
        att_pill = (
            '<span class="ev-chip" style="color:#5ee08a;background:rgba(94,224,138,.12);border:1px solid rgba(94,224,138,.35)">✅ Presença Confirmada</span>'
            if reg.attendance_recorded
            else '<span class="ev-chip" style="color:#f5b942;background:rgba(245,185,66,.12);border:1px solid rgba(245,185,66,.35)">⏳ Aguardando Presença</span>'
        )
        cert_txt = (
            f"{reg.workload_hours}h certificáveis"
            if reg.issues_certificate
            else "Atividade sem certificado"
        )
        with st.container(key=f"reg_card_{reg.registration_id}"):
            c1, c2 = st.columns([2.8, 1.4], vertical_alignment="center")
            with c1:
                st.markdown(
                    f"""
                    <div class="{ticket_cls}">
                      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:0.4rem;">
                        {status_pill} {att_pill}
                      </div>
                      <p class="ev-title">{reg.event_title}</p>
                      <div class="ev-sub">Inscrito em {format_iso_dt(reg.created_at)} · {cert_txt}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c2:
                if reg.status == "CONFIRMED":
                    if reg.attendance_recorded and reg.issues_certificate:
                        if st.button(
                            "Emitir Certificado",
                            key=f"btn_cert_{reg.registration_id}",
                            type="primary",
                            icon=":material/workspace_premium:",
                            width="stretch",
                        ):
                            cert = dash_vm.issue_certificate(reg.registration_id)
                            if cert:
                                show_certificate_dialog(cert)
                    if st.button(
                        "Cancelar Vaga",
                        key=f"btn_cancel_{reg.registration_id}",
                        icon=":material/cancel:",
                        width="stretch",
                    ):
                        _confirm_cancel_dialog(
                            reg.registration_id, reg.event_title, dash_vm
                        )


def render_participant_view(
    events_vm: EventsViewModel, dash_vm: DashboardViewModel
) -> None:
    render_solar_hero(
        title_prefix="Programação &",
        title_em="Meus Ingressos",
        subtitle="Explore as atividades da IV Semana Integrada, acompanhe locais/horários e emita seus certificados.",
        badge_text="Portal do Participante",
    )

    tab_explore, tab_tickets, tab_notifs = st.tabs(
        ["Explorar Eventos", "Meus Ingressos", "Notificações"]
    )

    with tab_explore:
        _explore_events_fragment(events_vm)

    with tab_tickets:
        _my_tickets_fragment(dash_vm)

    with tab_notifs:
        notifs = dash_vm.fetch_my_notifications()
        if not notifs:
            st.info(
                "Você ainda não recebeu notificações.",
                icon=":material/notifications_off:",
            )
        else:
            for n in notifs:
                with st.container(key=f"reg_card_{n.notification_id}"):
                    st.markdown(
                        f'<span class="ev-chip" style="color:#5b8def;background:rgba(91,141,239,.14);border:1px solid rgba(91,141,239,.35)">'
                        f"📩 {n.channel}</span>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**{n.subject}**")
                    st.write(n.message)
                    st.caption(f"Enviada em {format_iso_dt(n.created_at)}")
