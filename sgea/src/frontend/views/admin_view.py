import plotly.graph_objects as go
import streamlit as st

from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.viewmodels.events_vm import EventsViewModel
from sgea.src.frontend.views.components import (
    render_event_card_body,
    render_kpi_card,
)


def render_admin_view(
    events_vm: EventsViewModel, dash_vm: DashboardViewModel
) -> None:
    if toast := (events_vm.pop_toast() or dash_vm.pop_toast()):
        st.toast(toast, icon=":material/check_circle:")
    if err := (events_vm.pop_error() or dash_vm.pop_error()):
        st.error(err, icon=":material/error:")

    tab_rep, tab_approve, tab_users = st.tabs(
        [
            ":material/analytics: Relatórios Gerais",
            ":material/approval: Aprovar Eventos",
            ":material/manage_accounts: Gestão de Usuários (SOA)",
        ]
    )

    with tab_rep:
        summary = dash_vm.fetch_summary_report()
        if summary:
            k1, k2, k3, k4 = st.columns(4)
            with k1:
                render_kpi_card(0, "Total de Eventos", summary.total_events)
            with k2:
                render_kpi_card(1, "Inscrições Confirmadas", summary.confirmed_registrations)
            with k3:
                render_kpi_card(2, "População Externa", summary.external_participants)
            with k4:
                render_kpi_card(3, "Certificados Emitidos", summary.certificates_issued)

            c_left, c_right = st.columns(2)
            with c_left:
                fig_events = go.Figure(
                    data=[
                        go.Bar(
                            x=["Aprovados", "Pendentes", "Rejeitados"],
                            y=[
                                summary.approved_events,
                                summary.pending_events,
                                summary.rejected_events,
                            ],
                            marker_color=["#22c55e", "#f59e0b", "#ef4444"],
                        )
                    ]
                )
                fig_events.update_layout(
                    title="Eventos por Status",
                    height=320,
                    margin=dict(l=20, r=20, t=45, b=20),
                )
                st.plotly_chart(fig_events, width="stretch")

            with c_right:
                fig_regs = go.Figure(
                    data=[
                        go.Bar(
                            x=["Confirmadas", "Presenças", "Certificados", "Público Externo", "Canceladas"],
                            y=[
                                summary.confirmed_registrations,
                                summary.total_attendances,
                                summary.certificates_issued,
                                summary.external_participants,
                                summary.cancelled_registrations,
                            ],
                            marker_color=["#3b82f6", "#10b981", "#8b5cf6", "#06b6d4", "#94a3b8"],
                        )
                    ]
                )
                fig_regs.update_layout(
                    title="Funil de Inscrições e População Atendida",
                    height=320,
                    margin=dict(l=20, r=20, t=45, b=20),
                )
                st.plotly_chart(fig_regs, width="stretch")

    with tab_approve:
        pending_events = events_vm.fetch_events(status_filter="PENDING")
        if not pending_events:
            st.success("Nenhum evento pendente de aprovação!", icon=":material/task_alt:")
        else:
            cols = st.columns(2)
            for idx, ev in enumerate(pending_events):
                with cols[idx % 2]:
                    with st.container(key=f"event_card_{idx % 6}"):
                        render_event_card_body(ev)
                        b1, b2 = st.columns(2)
                        if b1.button(
                            "Aprovar",
                            key=f"btn_app_{ev.event_id}",
                            type="primary",
                            icon=":material/check:",
                            width="stretch",
                        ):
                            if events_vm.review_event(ev.event_id, True):
                                st.rerun()
                        if b2.button(
                            "Rejeitar",
                            key=f"btn_rej_{ev.event_id}",
                            icon=":material/close:",
                            width="stretch",
                        ):
                            if events_vm.review_event(ev.event_id, False):
                                st.rerun()

    with tab_users:
        with st.expander("➕ Criar novo usuário (Organizador / Admin / Participante)"):
            with st.form("admin_create_user", clear_on_submit=True):
                u_name = st.text_input("Nome")
                u_email = st.text_input("E-mail")
                u_pass = st.text_input("Senha", type="password")
                u_role = st.selectbox("Papel RBAC", ["ORGANIZER", "PARTICIPANT", "ADMIN"])
                if st.form_submit_button("Criar Usuário", type="primary", width="stretch"):
                    if dash_vm.create_user(u_name, u_email, u_pass, u_role):
                        st.rerun()

        users = dash_vm.fetch_users()
        for idx, u in enumerate(users):
            with st.container(key=f"reg_card_{idx % 6}"):
                c1, c2, c3 = st.columns([2.5, 1.2, 1])
                c1.markdown(f"**{u.name}** (`{u.email}`)")
                c1.caption(f"Papel: **{u.role}** • {'Ativo' if u.is_active else 'Inativo'}")
                new_role = c2.selectbox(
                    "Papel",
                    ["PARTICIPANT", "ORGANIZER", "ADMIN"],
                    index=["PARTICIPANT", "ORGANIZER", "ADMIN"].index(u.role),
                    key=f"role_sel_{u.id}",
                    label_visibility="collapsed",
                )
                if new_role != u.role:
                    if dash_vm.update_user_role(u.id, new_role):
                        st.rerun()
                toggle_label = "Desativar" if u.is_active else "Ativar"
                if c3.button(toggle_label, key=f"toggle_u_{u.id}", width="stretch"):
                    if dash_vm.update_user_status(u.id, not u.is_active):
                        st.rerun()
