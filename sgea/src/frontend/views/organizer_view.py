from datetime import date, datetime, time, timezone

import streamlit as st

from sgea.src.frontend.models.dtos import EventDTO
from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.viewmodels.events_vm import EventsViewModel
from sgea.src.frontend.views.components import (
    EVENT_TYPE_LABELS,
    format_iso_dt,
    render_event_card_body,
    render_metrics_grid,
    render_solar_hero,
)


@st.dialog("📋 Chamada Rápida", width="medium")
def _quick_attendance_dialog(
    ev: EventDTO, dash_vm: DashboardViewModel
) -> None:
    st.markdown(f"### {ev.title}")
    regs = dash_vm.fetch_event_registrations(ev.event_id)
    if not regs:
        st.info("Nenhum inscrito confirmado nesta atividade.")
        return

    present = sum(1 for r in regs if r.attendance_recorded)
    pct = round(100 * present / len(regs))
    st.markdown(
        f'<div class="bar-l"><span><b>{present}</b> / {len(regs)} presentes</span><span>{pct}%</span></div>'
        f'<div class="bar"><i style="width:{pct}%;background:linear-gradient(90deg,#5ee08a,#2fa24a)"></i></div>'
        '<div style="height:0.65rem"></div>',
        unsafe_allow_html=True,
    )
    st.caption("🔒 Privacidade: exibição restrita apenas ao nome do participante.")

    for reg in regs:
        c1, c2 = st.columns([2.4, 1.4], vertical_alignment="center")
        c1.markdown(f"**{reg.user_name}**")
        btn_txt = "Presente ✓" if reg.attendance_recorded else "Confirmar"
        if c2.button(
            btn_txt,
            key=f"dlg_att_{reg.registration_id}",
            type="secondary" if reg.attendance_recorded else "primary",
            width="stretch",
        ):
            if dash_vm.record_attendance(
                reg.registration_id, not reg.attendance_recorded
            ):
                st.rerun()


@st.dialog("✏️ Editar Atividade", width="medium")
def _edit_event_dialog(ev: EventDTO, events_vm: EventsViewModel) -> None:
    start_dt = datetime.fromisoformat(ev.start_time)
    end_dt = datetime.fromisoformat(ev.end_time)
    type_keys = list(EVENT_TYPE_LABELS.keys())

    with st.form(f"edit_ev_{ev.event_id}", border=False):
        title = st.text_input("Título", value=ev.title)
        description = st.text_area("Descrição", value=ev.description)
        ev_type = st.selectbox(
            "Eixo / Tipo",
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
def _attendance_mobile_fragment(
    events_vm: EventsViewModel, dash_vm: DashboardViewModel
) -> None:
    my_events = events_vm.fetch_events(only_mine=True)
    if not my_events:
        st.info("Você ainda não criou nenhum evento.", icon=":material/info:")
        return

    st.markdown("### Chamada em campo")
    selected_id = st.selectbox(
        "Escolha a atividade para chamada",
        options=[e.event_id for e in my_events],
        format_func=lambda eid: next(
            (f"{e.title} ({e.occupied_seats}/{e.capacity} inscritos)" for e in my_events if e.event_id == eid),
            eid,
        ),
        key="org_attendance_ev",
        label_visibility="collapsed",
    )

    regs = dash_vm.fetch_event_registrations(selected_id)
    if err := dash_vm.pop_error():
        st.error(err, icon=":material/error:")
    if toast := dash_vm.pop_toast():
        st.toast(toast, icon=":material/check_circle:")

    if not regs:
        st.info("Nenhum inscrito confirmado nesta atividade ainda.")
        return

    present_count = sum(1 for r in regs if r.attendance_recorded)
    pct = round(100 * present_count / len(regs))
    st.markdown(
        f'<div class="bar-l"><span><b>{present_count}</b> / {len(regs)} presentes registrados</span><span>{pct}%</span></div>'
        f'<div class="bar"><i style="width:{pct}%;background:linear-gradient(90deg,#5ee08a,#2fa24a)"></i></div>'
        '<div style="height:0.8rem"></div>',
        unsafe_allow_html=True,
    )

    filter_name = st.text_input(
        "Filtrar participante por nome",
        placeholder="Digite o nome do aluno...",
        key="org_att_search",
    )
    if filter_name.strip():
        q = filter_name.strip().lower()
        regs = [r for r in regs if q in r.user_name.lower()]

    st.caption("🔒 Privacidade: exibição restrita apenas ao nome dos participantes.")

    for reg in regs:
        with st.container(key=f"reg_card_{reg.registration_id}"):
            c1, c2 = st.columns([2.6, 1.4], vertical_alignment="center")
            with c1:
                st.markdown(f"**{reg.user_name}**")
                st.caption(f"Inscrito em {format_iso_dt(reg.created_at)}")
            with c2:
                btn_label = "Presente ✓" if reg.attendance_recorded else "Confirmar Presença"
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
    render_solar_hero(
        title_prefix="Workspace do",
        title_em="Organizador",
        subtitle="Gerencie suas atividades, acompanhe vagas e realize a chamada móvel em campo.",
        badge_text="Organizador · Docente / Grêmio",
    )

    if toast := (events_vm.pop_toast() or dash_vm.pop_toast()):
        st.toast(toast, icon=":material/check_circle:")
    if err := (events_vm.pop_error() or dash_vm.pop_error()):
        st.error(err, icon=":material/error:")

    tab_mine, tab_att, tab_create = st.tabs(
        ["Meus Eventos", "Chamada Mobile (Presença)", "Criar Evento"]
    )

    with tab_mine:
        my_events = events_vm.fetch_events(only_mine=True)
        render_metrics_grid(
            [
                ("Minhas Atividades", len(my_events), "📅"),
                ("Aprovadas", sum(1 for e in my_events if e.status == "APPROVED"), "✅"),
                ("Total de Inscritos", sum(e.occupied_seats for e in my_events), "👥"),
            ]
        )

        if not my_events:
            st.info("Você ainda não possui eventos submetidos.")
        else:
            cols = None
            for idx, ev in enumerate(my_events):
                if idx % 2 == 0:
                    cols = st.columns(2, gap="medium")
                with cols[idx % 2]:
                    with st.container(key=f"ev_org_{ev.event_id}"):
                        render_event_card_body(ev)
                        b1, b2 = st.columns(2)
                        if b1.button(
                            "📋 Chamada",
                            key=f"btn_call_{ev.event_id}",
                            width="stretch",
                        ):
                            _quick_attendance_dialog(ev, dash_vm)
                        if b2.button(
                            "✏️ Editar",
                            key=f"btn_edit_{ev.event_id}",
                            width="stretch",
                        ):
                            _edit_event_dialog(ev, events_vm)

    with tab_att:
        _attendance_mobile_fragment(events_vm, dash_vm)

    with tab_create:
        with st.form("create_event_form", clear_on_submit=True, border=False):
            st.markdown("### Novo evento")
            title = st.text_input("Título da atividade")
            description = st.text_area("Descrição", height=100)
            ev_type = st.selectbox(
                "Eixo / Tipo de evento",
                options=list(EVENT_TYPE_LABELS.keys()),
                format_func=lambda k: EVENT_TYPE_LABELS[k],
            )
            location = st.text_input("Local (ex.: Auditório, Lab. 01, Sindicato Rural)")
            c1, c2 = st.columns(2)
            d_start = c1.date_input("Data de início", value=date.today())
            t_start = c2.time_input("Hora de início", value=time(14, 0))
            c3, c4 = st.columns(2)
            d_end = c3.date_input("Data de término", value=date.today())
            t_end = c4.time_input("Hora de término", value=time(18, 0))
            c5, c6 = st.columns(2)
            capacity = c5.number_input("Capacidade de vagas", min_value=1, value=40)
            workload_hours = c6.number_input("Carga horária (h)", min_value=0, value=4)
            issues_cert = st.checkbox("Evento gera certificado", value=True)
            auto_reopen = st.checkbox(
                "Reabrir vaga automaticamente em cancelamentos (desmarque para remanejamento manual)",
                value=True,
            )

            if st.form_submit_button(
                "Submeter para Aprovação",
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
