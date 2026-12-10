import streamlit as st

st.set_page_config(
    page_title="SGEA | Sistema de Gerenciamento de Eventos Acadêmicos",
    page_icon="🎓",
    layout="wide",
)

from sgea.src.frontend.services.api_client import SgeaApiClient
from sgea.src.frontend.viewmodels.auth_vm import AuthViewModel
from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.viewmodels.events_vm import EventsViewModel
from sgea.src.frontend.views.admin_view import render_admin_view
from sgea.src.frontend.views.auth_view import render_auth_view
from sgea.src.frontend.views.components import inject_motion_css, render_hero
from sgea.src.frontend.views.organizer_view import render_organizer_view
from sgea.src.frontend.views.participant_view import render_participant_view


def main() -> None:
    inject_motion_css()

    api = SgeaApiClient()
    auth_vm = AuthViewModel(api)
    events_vm = EventsViewModel(api, auth_vm)
    dash_vm = DashboardViewModel(api, auth_vm)

    if not auth_vm.is_authenticated:
        render_auth_view(auth_vm, dash_vm)
        return

    user = auth_vm.current_user
    assert user is not None

    if toast := auth_vm.pop_toast():
        st.toast(toast, icon=":material/waving_hand:")

    with st.sidebar:
        st.markdown("### 🎓 SGEA")
        st.markdown(f"**{user.name}**")
        st.caption(f"{user.email}")
        st.markdown(f"Perfil RBAC: `{user.role}`")
        st.divider()
        if st.button("Sair", icon=":material/logout:", width="stretch"):
            auth_vm.logout()
            st.rerun()

    render_hero(
        title=f"Painel {user.role.title()}",
        subtitle="Interface MVVM conectada ao Orquestrador (:8000) e Auth SOA (:8001).",
        badge=f"RBAC • {user.role}",
    )

    if user.role == "PARTICIPANT":
        render_participant_view(events_vm, dash_vm)
    elif user.role == "ORGANIZER":
        render_organizer_view(events_vm, dash_vm)
    elif user.role == "ADMIN":
        render_admin_view(events_vm, dash_vm)


if __name__ == "__main__":
    main()
