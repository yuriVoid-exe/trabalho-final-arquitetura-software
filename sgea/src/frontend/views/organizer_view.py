from datetime import date, datetime, time, timezone

import streamlit as st

from sgea.src.frontend.models.dtos import EventDTO
from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.viewmodels.events_vm import EventsViewModel
from sgea.src.frontend.views.components import (
    EVENT_TYPE_LABELS,
    format_iso_dt,
    render_event_card_body,
)


@st.dialog("✏️ Editar Evento", width="medium")
def _edit_event_dialog(ev: EventDTO, events_vm: EventsViewModel) -> None:
    start_dt = datetime.fromisoformat(ev.start_time)
    end_dt = datetime.fromisoformat(ev.end_time)
    type_keys = list(EVENT_TYPE_LABELS.keys())

    with st.form(f"edit_ev_{ev.event_id}"):
        title = st.text_input("Título", value=ev.title)
        description = st.text_area("Descrição", value=ev.description)
        ev_type = st.selectbox(
            "Tipo",
            options=type_keys,
            index=type_keys.index(ev.event_type) if ev.event_type in type_keys else 0,
            format_func=lambda k: EVENT_TYPE_LABELS[k],
        )
        location = st.text_input("Local", value=ev.location)
        c1, c2 = st.columns(2)
        d_start = c1.date_input("Data início", value=start_dt.date())
        t_start = c2.time_input("Hora início", value=start_dt.time())
        c3, c4 = st.columns(2)
        d_end = c3.date_input("Data fim", value=end_dt.date())
        t_end = c4.time_input("Hora fim", value=end_dt.time())
        c5, c6 = st.columns(2)
        capacity = c5.number_input("Capacidade", min_value=1, value=ev.capacity)
        workload_hours = c6.number_input(
            "Carga horária (h)", min_value=0, value=ev.workload_hours
        )
        issues_cert = st.checkbox("Emite certificado", value=ev.issues_certificate)
        auto_reopen = st.checkbox(
            "Reabrir vaga automaticamente ao cancelar", value=ev.auto_reopen_seat
        )

        if st.form_submit_button("Salvar alterações", type="primary", width="stretch"):
            iso_start = datetime.combine(d_start, t_start, tzinfo=timezone.utc).isoformat()
            iso_end = datetime.combine(d_end, t_end, tzinfo=timezone.utc).isoformat()
            if events_vm.update_event(
                ev.event_id,
                title,
                description,
                ev_type,
                location,
                iso_start,
                iso_end,
                int(capacity),
                workload_hours=int(workload_hours),
                issues_certificate=issues_cert,
                auto_reopen_seat=auto_reopen,
            ):
                st.rerun()


@st.fragment
def _attendance_fragment(events_vm: EventsViewModel, dash_vm: DashboardViewModel) -> None:
    my_events = events_vm.fetch_events(only_mine=True)
    if not my_events:
        st.info("Você ainda não criou nenhum evento.")
        return

    selected_id = st.selectbox(
        "Selecione o evento",
        options=[e.event_id for e in my_events],
        format_func=lambda eid: next(
            (f"{e.title} ({e.occupied_seats}/{e.capacity})" for e in my_events if e.event_id == eid),
            eid,
        ),
        key="org_attendance_ev",
    )

    regs = dash_vm.fetch_event_registrations(selected_id)
    if err := dash_vm.pop_error():
        st.error(err, icon=":material/error:")
    if toast := dash_vm.pop_toast():
        st.toast(toast, icon=":material/check_circle:")

    if not regs:
        st.info("Nenhum inscrito confirmado neste evento.")
        return

    st.caption("🔒 Conformidade LGPD (IFNMG): exibição restrita apenas ao nome do participante.")
    for idx, reg in enumerate(regs):
        with st.container(key=f"reg_card_{idx % 6}"):
            c1, c2 = st.columns([3, 1.3])
            with c1:
                st.markdown(f"**{reg.user_name}**")
                st.caption(f"Inscrito em {format_iso_dt(reg.created_at)}")
            with c2:
                btn_label = "Presença OK" if reg.attendance_recorded else "Registrar Presença"
                if st.button(
                    btn_label,
                    key=f"btn_att_{reg.registration_id}",
                    type="secondary" if reg.attendance_recorded else "primary",
                    icon=":material/check_circle:" if reg.attendance_recorded else ":material/fact_check:",
                    width="stretch",
                ):
                    dash_vm.record_attendance(
                        reg.registration_id, not reg.attendance_recorded
                    )
                    st.rerun()


def render_organizer_view(
    events_vm: EventsViewModel, dash_vm: DashboardViewModel
) -> None:
    if toast := events_vm.pop_toast():
        st.toast(toast, icon=":material/check_circle:")
    if err := events_vm.pop_error():
        st.error(err, icon=":material/error:")

    tab_mine, tab_create, tab_att = st.tabs(
        [
            ":material/folder_managed: Meus Eventos",
            ":material/add_circle: Criar Evento",
            ":material/fact_check: Inscritos & Presença",
        ]
    )

    with tab_mine:
        my_events = events_vm.fetch_events(only_mine=True)
        if not my_events:
            st.info("Você ainda não possui eventos cadastrados.")
        else:
            cols = st.columns(2)
            for idx, ev in enumerate(my_events):
                with cols[idx % 2]:
                    with st.container(key=f"event_card_{idx % 6}"):
                        render_event_card_body(ev)
                        if st.button(
                            "Editar Evento",
                            key=f"btn_edit_{ev.event_id}",
                            icon=":material/edit:",
                            width="stretch",
                        ):
                            _edit_event_dialog(ev, events_vm)

    with tab_create:
        with st.form("create_event_form", clear_on_submit=True):
            title = st.text_input("Título do evento")
            description = st.text_area("Descrição")
            ev_type = st.selectbox(
                "Tipo de evento",
                options=list(EVENT_TYPE_LABELS.keys()),
                format_func=lambda k: EVENT_TYPE_LABELS[k],
            )
            location = st.text_input("Local / Sala / Auditório")
            c1, c2 = st.columns(2)
            d_start = c1.date_input("Data de início", value=date.today())
            t_start = c2.time_input("Hora de início", value=time(14, 0))
            c3, c4 = st.columns(2)
            d_end = c3.date_input("Data de término", value=date.today())
            t_end = c4.time_input("Hora de término", value=time(18, 0))
            c5, c6 = st.columns(2)
            capacity = c5.number_input("Capacidade de vagas", min_value=1, value=50)
            workload_hours = c6.number_input("Carga horária (horas)", min_value=0, value=4)
            issues_cert = st.checkbox("Evento gera certificado", value=True)
            auto_reopen = st.checkbox(
                "Reabrir vaga automaticamente em cancelamentos (desmarque para remanejamento manual)",
                value=True,
            )

            if st.form_submit_button(
                "Submeter Evento",
                type="primary",
                icon=":material/publish:",
                width="stretch",
            ):
                iso_start = datetime.combine(d_start, t_start, tzinfo=timezone.utc).isoformat()
                iso_end = datetime.combine(d_end, t_end, tzinfo=timezone.utc).isoformat()
                if events_vm.create_event(
                    title,
                    description,
                    ev_type,
                    location,
                    iso_start,
                    iso_end,
                    int(capacity),
                    workload_hours=int(workload_hours),
                    issues_certificate=issues_cert,
                    auto_reopen_seat=auto_reopen,
                ):
                    st.rerun()

    with tab_att:
        _attendance_fragment(events_vm, dash_vm)
