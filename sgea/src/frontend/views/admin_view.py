import plotly.graph_objects as go
import streamlit as st

from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.viewmodels.events_vm import EventsViewModel
from sgea.src.frontend.views.components import (
    render_event_card_body,
    render_metrics_grid,
    render_solar_hero,
)

ROLE_LABELS_PT = {
    "PARTICIPANT": "Participante",
    "ORGANIZER": "Organizador",
    "ADMIN": "Administrador",
}


@st.dialog("🗑️ Confirmar Exclusão de Usuário", width="small")
def _confirm_delete_user_dialog(
    user_id: str, user_name: str, user_email: str, dash_vm: DashboardViewModel
) -> None:
    st.warning(
        f"Deseja excluir permanentemente a conta de **{user_name}** (`{user_email}`)?",
        icon=":material/warning:",
    )
    c1, c2 = st.columns(2)
    if c1.button("Cancelar", width="stretch"):
        st.rerun()
    if c2.button(
        "Confirmar Exclusão",
        type="primary",
        icon=":material/delete_forever:",
        width="stretch",
    ):
        dash_vm.delete_user(user_id)
        st.rerun()


def render_admin_view(
    events_vm: EventsViewModel, dash_vm: DashboardViewModel
) -> None:
    render_solar_hero(
        title_prefix="Governança &",
        title_em="Indicadores",
        subtitle="Aprovação de calendário, prestação de contas e gestão de usuários do campus.",
        badge_text="Administração · Direção / Coordenações",
    )

    if toast := (events_vm.pop_toast() or dash_vm.pop_toast()):
        st.toast(toast, icon=":material/check_circle:")
    if err := (events_vm.pop_error() or dash_vm.pop_error()):
        st.error(err, icon=":material/error:")

    pending_events = events_vm.fetch_events(status_filter="PENDING")
    pending_label = (
        f"Aprovações ({len(pending_events)})" if pending_events else "Aprovações"
    )

    tab_overview, tab_approve, tab_users = st.tabs(
        ["Visão Geral", pending_label, "Usuários"]
    )

    with tab_overview:
        summary = dash_vm.fetch_summary_report()
        if summary:
            render_metrics_grid(
                [
                    ("Total de Eventos", summary.total_events, "📅"),
                    ("Inscrições Confirmadas", summary.confirmed_registrations, "🎟️"),
                    ("População Externa", summary.external_participants, "🌍"),
                    ("Certificados Emitidos", summary.certificates_issued, "🎓"),
                ]
            )

            c_left, c_right = st.columns(2, gap="medium")
            with c_left:
                with st.container(key="glass_box_chart_events"):
                    fig_events = go.Figure(
                        data=[
                            go.Bar(
                                x=["Aprovados", "Pendentes", "Rejeitados"],
                                y=[
                                    summary.approved_events,
                                    summary.pending_events,
                                    summary.rejected_events,
                                ],
                                marker_color=["#3ddc6b", "#f5b942", "#e11d48"],
                            )
                        ]
                    )
                    fig_events.update_layout(
                        title=dict(text="Calendário por Status", font=dict(color="#ffffff")),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#cbd5e1"),
                        xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
                        yaxis=dict(gridcolor="rgba(255,255,255,0.08)"),
                        height=320,
                        margin=dict(l=20, r=20, t=48, b=20),
                    )
                    st.plotly_chart(fig_events, width="stretch")

            with c_right:
                with st.container(key="glass_box_chart_regs"):
                    fig_regs = go.Figure(
                        data=[
                            go.Bar(
                                x=["Confirmadas", "Presenças", "Certificados", "Externos", "Canceladas"],
                                y=[
                                    summary.confirmed_registrations,
                                    summary.total_attendances,
                                    summary.certificates_issued,
                                    summary.external_participants,
                                    summary.cancelled_registrations,
                                ],
                                marker_color=["#5b8def", "#3ddc6b", "#f5b942", "#2dd4bf", "#94a3b8"],
                            )
                        ]
                    )
                    fig_regs.update_layout(
                        title=dict(text="Funil de Participação & População Atendida", font=dict(color="#ffffff")),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#cbd5e1"),
                        xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
                        yaxis=dict(gridcolor="rgba(255,255,255,0.08)"),
                        height=320,
                        margin=dict(l=20, r=20, t=48, b=20),
                    )
                    st.plotly_chart(fig_regs, width="stretch")

    with tab_approve:
        if not pending_events:
            st.success(
                "Nenhum evento pendente de aprovação no momento!",
                icon=":material/task_alt:",
            )
        else:
            cols = None
            for idx, ev in enumerate(pending_events):
                if idx % 2 == 0:
                    cols = st.columns(2, gap="medium")
                with cols[idx % 2]:
                    with st.container(key=f"ev_adm_{ev.event_id}"):
                        render_event_card_body(ev)
                        b1, b2 = st.columns(2)
                        if b1.button(
                            "Aprovar Evento",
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
        with st.expander("➕ Criar novo usuário institucional"):
            with st.form("admin_create_user", clear_on_submit=True, border=False):
                c1, c2 = st.columns(2)
                u_name = c1.text_input("Nome completo")
                u_email = c2.text_input("E-mail")
                c3, c4 = st.columns(2)
                u_pass = c3.text_input("Senha", type="password")
                u_role = c4.selectbox(
                    "Perfil de acesso",
                    ["ORGANIZER", "PARTICIPANT", "ADMIN"],
                    format_func=lambda r: ROLE_LABELS_PT[r],
                )
                if st.form_submit_button("Criar Usuário", type="primary", width="stretch"):
                    if dash_vm.create_user(u_name, u_email, u_pass, u_role):
                        st.rerun()

        users = dash_vm.fetch_users()
        c_search, c_role_f = st.columns([2, 1])
        u_query = c_search.text_input(
            "Buscar usuário", placeholder="Nome ou e-mail...", key="adm_u_search"
        )
        u_role_filter = c_role_f.selectbox(
            "Filtrar perfil",
            ["ALL", "ADMIN", "ORGANIZER", "PARTICIPANT"],
            format_func=lambda r: "Todos os Perfis" if r == "ALL" else ROLE_LABELS_PT[r],
            key="adm_u_role",
        )
        if u_query.strip():
            q = u_query.strip().lower()
            users = [u for u in users if q in u.name.lower() or q in u.email.lower()]
        if u_role_filter != "ALL":
            users = [u for u in users if u.role == u_role_filter]

        current_admin_id = dash_vm.auth_vm.current_user.id if dash_vm.auth_vm.current_user else ""

        for u in users:
            with st.container(key=f"reg_card_{u.id}"):
                c1, c2, c3, c4 = st.columns([2.2, 1.15, 0.9, 0.9], vertical_alignment="center")
                c1.markdown(f"**{u.name}** · `{u.email}`")
                c1.caption(f"Status: {'🟢 Ativo' if u.is_active else '🔴 Inativo'}")
                new_role = c2.selectbox(
                    "Perfil",
                    ["PARTICIPANT", "ORGANIZER", "ADMIN"],
                    index=["PARTICIPANT", "ORGANIZER", "ADMIN"].index(u.role),
                    format_func=lambda r: ROLE_LABELS_PT[r],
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
                if c4.button(
                    "🗑️ Excluir",
                    key=f"del_u_{u.id}",
                    disabled=(u.id == current_admin_id),
                    width="stretch",
                ):
                    _confirm_delete_user_dialog(u.id, u.name, u.email, dash_vm)
