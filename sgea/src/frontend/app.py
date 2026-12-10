import streamlit as st

_is_logged = bool(st.session_state.get("auth_token") and st.session_state.get("auth_user"))
st.set_page_config(
    page_title="SGEA | IFNMG Campus Janaúba",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded" if _is_logged else "collapsed",
)

from sgea.src.frontend.services.api_client import SgeaApiClient
from sgea.src.frontend.viewmodels.auth_vm import AuthViewModel
from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.viewmodels.events_vm import EventsViewModel
from sgea.src.frontend.views.admin_view import render_admin_view
from sgea.src.frontend.views.auth_view import render_auth_view
from sgea.src.frontend.views.components import (
    get_logo_uri,
    inject_motion_css,
    render_top_navbar,
    render_video_background,
)
from sgea.src.frontend.views.organizer_view import render_organizer_view
from sgea.src.frontend.views.participant_view import render_participant_view

ROLE_LABELS = {
    "PARTICIPANT": "Participante",
    "ORGANIZER": "Organizador",
    "ADMIN": "Administrador",
}


def main() -> None:
    api = SgeaApiClient()
    auth_vm = AuthViewModel(api)
    events_vm = EventsViewModel(api, auth_vm)
    dash_vm = DashboardViewModel(api, auth_vm)

    if not auth_vm.is_authenticated:
        render_auth_view(auth_vm, dash_vm)
        return

    inject_motion_css()
    render_video_background()

    user = auth_vm.current_user
    assert user is not None

    if toast := auth_vm.pop_toast():
        st.toast(toast, icon=":material/waving_hand:")

    logo_uri = get_logo_uri()
    logo_sb = (
        f'<div class="sb-logo"><img src="{logo_uri}" alt="IFNMG Campus Janaúba"></div>'
        if logo_uri
        else ""
    )
    role_pt = ROLE_LABELS.get(user.role, user.role)

    with st.sidebar:
        st.markdown(
            f"""
            {logo_sb}
            <div class="sb-brand">🎓 SGEA · Eventos Acadêmicos</div>
            <div class="sb-name">{user.name}</div>
            <div class="sb-mail">{user.email}</div>
            <span class="pill-mono">PERFIL · {role_pt.upper()}</span>
            <div class="sb-note">IFNMG · Campus Janaúba</div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("⎋  Sair da Conta", width="stretch", key="sair_conta"):
            auth_vm.logout()
            st.rerun()

    render_top_navbar(user_name=user.name, role=user.role)

    if user.role == "PARTICIPANT":
        render_participant_view(events_vm, dash_vm)
    elif user.role == "ORGANIZER":
        render_organizer_view(events_vm, dash_vm)
    elif user.role == "ADMIN":
        render_admin_view(events_vm, dash_vm)


if __name__ == "__main__":
    main()
