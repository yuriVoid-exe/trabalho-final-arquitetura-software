import streamlit as st

from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.viewmodels.events_vm import EventsViewModel
from sgea.src.frontend.views.components import (
    EVENT_TYPE_LABELS,
    format_iso_dt,
    render_event_card_body,
    render_lottie_success,
    render_status_badge,
    show_certificate_dialog,
)


@st.fragment
def _catalog_fragment(events_vm: EventsViewModel) -> None:
    col_f1, col_f2, col_f3 = st.columns([2, 1.2, 1.1])
    search_term = col_f1.text_input(
        "Buscar evento",
        placeholder="Digite título ou local...",
        key="part_search",
    )
    selected_type = col_f2.selectbox(
        "Tipo de evento",
        options=["ALL", *EVENT_TYPE_LABELS.keys()],
        format_func=lambda k: "Todos" if k == "ALL" else EVENT_TYPE_LABELS[k],
        key="part_type_filter",
    )
    is_external = col_f3.checkbox(
        "Visitante externo",
        value=False,
        key="part_is_external",
        help="Marque caso não pertença ao quadro interno do campus.",
    )

    events = events_vm.fetch_events(
        event_type=None if selected_type == "ALL" else selected_type
    )
    if search_term.strip():
        q = search_term.strip().lower()
        events = [
            e
            for e in events
            if q in e.title.lower() or q in e.location.lower()
        ]

    if err := events_vm.pop_error():
        st.error(err, icon=":material/error:")
    if toast := events_vm.pop_toast():
        st.toast(toast, icon=":material/check_circle:")

    if last_enroll := events_vm.pop_last_enrollment():
        with st.container(key="enrollment_feedback"):
            c_anim, c_msg = st.columns([1, 4])
            with c_anim:
                render_lottie_success(key="enroll_ok", height=75)
            with c_msg:
                st.success(
                    f"Inscrição confirmada em **{last_enroll.registration.event_title}**! "
                    f"Notificação: `{last_enroll.notification_status}`"
                )

    if not events:
        st.info("Nenhum evento aprovado encontrado no momento.", icon=":material/info:")
        return

    cols = st.columns(2)
    for idx, ev in enumerate(events):
        with cols[idx % 2]:
            with st.container(key=f"event_card_{idx % 6}"):
                render_event_card_body(ev)
                if st.button(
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
def _my_registrations_fragment(dash_vm: DashboardViewModel) -> None:
    include_cancelled = st.toggle(
        "Exibir inscrições canceladas", value=False, key="part_show_cancelled"
    )
    regs = dash_vm.fetch_my_registrations(include_cancelled=include_cancelled)

    if err := dash_vm.pop_error():
        st.error(err, icon=":material/error:")
    if toast := dash_vm.pop_toast():
        st.toast(toast, icon=":material/check_circle:")

    if not regs:
        st.info("Você ainda não possui inscrições.", icon=":material/inbox:")
        return

    for idx, reg in enumerate(regs):
        with st.container(key=f"reg_card_{idx % 6}"):
            c1, c2 = st.columns([3, 1.3])
            with c1:
                st.html(
                    f"<div style='display:flex;align-items:center;gap:10px;'>"
                    f"<strong>{reg.event_title}</strong> {render_status_badge(reg.status)}"
                    f"</div>"
                )
                presenca = "✅ Presença confirmada" if reg.attendance_recorded else "⏳ Aguardando presença"
                cert_info = f" • {reg.workload_hours}h" if reg.issues_certificate else " • Sem certificado"
                st.caption(
                    f"Inscrito em {format_iso_dt(reg.created_at)} • {presenca}{cert_info}"
                )
            with c2:
                if reg.status == "CONFIRMED":
                    if reg.attendance_recorded and reg.issues_certificate:
                        if st.button(
                            "Certificado",
                            key=f"btn_cert_{reg.registration_id}",
                            type="primary",
                            icon=":material/workspace_premium:",
                            width="stretch",
                        ):
                            cert = dash_vm.issue_certificate(reg.registration_id)
                            if cert:
                                show_certificate_dialog(cert)
                    if st.button(
                        "Cancelar",
                        key=f"btn_cancel_{reg.registration_id}",
                        icon=":material/cancel:",
                        width="stretch",
                    ):
                        dash_vm.cancel_registration(reg.registration_id)
                        st.rerun()


def render_participant_view(
    events_vm: EventsViewModel, dash_vm: DashboardViewModel
) -> None:
    tab_cat, tab_regs, tab_notif = st.tabs(
        [
            ":material/event: Catálogo de Eventos",
            ":material/confirmation_number: Minhas Inscrições",
            ":material/notifications: Notificações",
        ]
    )

    with tab_cat:
        _catalog_fragment(events_vm)

    with tab_regs:
        _my_registrations_fragment(dash_vm)

    with tab_notif:
        notifs = dash_vm.fetch_my_notifications()
        if not notifs:
            st.info("Nenhuma notificação recebida até o momento.")
        else:
            for idx, n in enumerate(notifs):
                with st.container(key=f"reg_card_{idx % 6}"):
                    st.markdown(f"**{n.subject}** · `{n.channel}` · `{n.source_system}`")
                    st.write(n.message)
                    st.caption(f"Recebida em {format_iso_dt(n.created_at)}")
