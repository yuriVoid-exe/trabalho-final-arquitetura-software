import plotly.graph_objects as go
import streamlit as st

from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.viewmodels.events_vm import EventsViewModel
from sgea.src.frontend.views.components import (
    render_event_card_body,
    render_kpi_card,
)

_TEXT = "#e8ecff"
_GRID = "rgba(148, 163, 255, 0.14)"


def _style_figure(fig: go.Figure, title: str) -> go.Figure:
    """Aplica o tema 'Constelação' (fundo transparente, tipografia e grade sutil)."""
    fig.update_layout(
        title=dict(text=title, font=dict(family="Space Grotesk, Inter, sans-serif", size=16)),
        height=320,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=_TEXT),
        bargap=0.35,
        transition=dict(duration=600, easing="cubic-in-out"),
    )
    fig.update_xaxes(showgrid=False, linecolor=_GRID, tickfont=dict(color=_TEXT))
    fig.update_yaxes(gridcolor=_GRID, zerolinecolor=_GRID, tickfont=dict(color=_TEXT))
    fig.update_traces(marker_line_width=0, selector=dict(type="bar"))
    return fig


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
                render_kpi_card(
                    0, "Total de Eventos", summary.total_events,
                    icon="📅", accent="#a5b4fc",
                )
            with k2:
                render_kpi_card(
                    1, "Eventos Aprovados", summary.approved_events,
                    icon="✅", accent="#bef264",
                )
            with k3:
                render_kpi_card(
                    2, "Inscrições Confirmadas", summary.confirmed_registrations,
                    icon="🎟️", accent="#67e8f9",
                )
            with k4:
                render_kpi_card(
                    3, "Certificados Emitidos", summary.certificates_issued,
                    icon="🎓", accent="#fcd34d",
                )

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
                            marker_color=["#a3e635", "#fbbf24", "#fb7185"],
                        )
                    ]
                )
                st.plotly_chart(
                    _style_figure(fig_events, "Eventos por Status"), width="stretch"
                )

            with c_right:
                fig_regs = go.Figure(
                    data=[
                        go.Bar(
                            x=["Confirmadas", "Presenças", "Certificados", "Canceladas"],
                            y=[
                                summary.confirmed_registrations,
                                summary.total_attendances,
                                summary.certificates_issued,
                                summary.cancelled_registrations,
                            ],
                            marker_color=["#22d3ee", "#7c5cff", "#a3e635", "#94a3b8"],
                        )
                    ]
                )
                st.plotly_chart(
                    _style_figure(fig_regs, "Funil de Inscrições e Certificados"),
                    width="stretch",
                )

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
