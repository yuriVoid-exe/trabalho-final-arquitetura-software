from pathlib import Path

import streamlit as st

from sgea.src.frontend.viewmodels.auth_vm import AuthViewModel
from sgea.src.frontend.viewmodels.dashboard_vm import DashboardViewModel
from sgea.src.frontend.views.components import (
    render_certificate_card,
    render_lottie_success,
)

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

AUTH_HERO_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
  font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif !important;
}

#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {
  display: none !important;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
  background: transparent !important;
}
html, body {
  background: #06100c !important;
}

/* ---------- Vídeo de fundo responsivo ---------- */
.hero-bg {
  position: fixed;
  inset: 0;
  z-index: -2;
  overflow: hidden;
  background: radial-gradient(circle at 20% 20%, #103b24 0%, #06100c 72%);
}
.hero-bg video, .hero-bg .poster {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.hero-bg .poster {
  background-size: cover;
  background-position: center;
  display: none;
}
.hero-bg .v-mobile {
  display: none;
}
.hero-shade {
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  background: linear-gradient(
    180deg,
    rgba(6, 16, 12, 0.56) 0%,
    rgba(6, 16, 12, 0.30) 38%,
    rgba(6, 16, 12, 0.72) 100%
  );
}

@media (max-width: 768px), (orientation: portrait) and (max-width: 1024px) {
  .hero-bg .v-desktop { display: none; }
  .hero-bg .v-mobile  { display: block; }
}

@media (prefers-reduced-motion: reduce) {
  .hero-bg video { display: none !important; }
  .hero-bg .poster { display: block; }
  .hero-bg .poster.p-mobile { display: none; }
  @media (max-width: 768px) {
    .hero-bg .poster.p-desktop { display: none; }
    .hero-bg .poster.p-mobile  { display: block; }
  }
}

/* ---------- Conteúdo & Animações de Entrada ---------- */
.block-container {
  padding-top: 6vh !important;
  padding-bottom: 3rem !important;
  max-width: 540px !important;
}
@media (max-width: 768px) {
  .block-container {
    padding: 4.5vh 1rem 2rem !important;
  }
}

@keyframes rise {
  from { opacity: 0; transform: translateY(18px); }
  to   { opacity: 1; transform: none; }
}
@keyframes dotPulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50%      { transform: scale(1.28); opacity: 0.7; }
}

.hero-chip, .hero-title, .hero-sub {
  animation: rise 0.85s cubic-bezier(0.2, 0.7, 0.2, 1) both;
}
.hero-chip { animation-delay: 0.12s; }
.hero-title { animation-delay: 0.26s; }
.hero-sub { animation-delay: 0.40s; }
div[class*="st-key-auth_glass"] {
  animation: rise 0.85s 0.52s cubic-bezier(0.2, 0.7, 0.2, 1) both;
}

.hero-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  padding: 0.42rem 0.95rem;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0.03em;
  color: #e8f5ec;
  background: rgba(255, 255, 255, 0.11);
  border: 1px solid rgba(255, 255, 255, 0.20);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
}
.hero-chip i {
  display: inline-block;
  width: 0.52rem;
  height: 0.52rem;
  border-radius: 50%;
  background: #3ddc6b;
  box-shadow: 0 0 10px #3ddc6b;
  animation: dotPulse 2s ease-in-out infinite;
}

.hero-title {
  margin: 1rem 0 0.55rem !important;
  color: #ffffff !important;
  font-weight: 800 !important;
  line-height: 1.07 !important;
  font-size: clamp(2rem, 7vw, 3rem) !important;
  letter-spacing: -0.025em !important;
  text-shadow: 0 2px 24px rgba(0, 0, 0, 0.48);
}
.hero-title .accent {
  color: #5ee08a;
}

.hero-sub {
  color: rgba(255, 255, 255, 0.92);
  font-size: 1rem;
  line-height: 1.5;
  margin-bottom: 1.45rem;
  text-shadow: 0 1px 14px rgba(0, 0, 0, 0.65);
}

/* ---------- Cartão Glassmorphism ---------- */
div[class*="st-key-auth_glass"] {
  background: rgba(8, 20, 15, 0.62) !important;
  backdrop-filter: blur(18px) saturate(140%);
  -webkit-backdrop-filter: blur(18px) saturate(140%);
  border: 1px solid rgba(255, 255, 255, 0.18) !important;
  border-radius: 22px !important;
  padding: 1.35rem 1.3rem 1.2rem !important;
  box-shadow: 0 22px 60px rgba(0, 0, 0, 0.48) !important;
}

div[class*="st-key-auth_glass"] label p,
div[class*="st-key-auth_glass"] [data-testid="stCaptionContainer"] p {
  color: rgba(255, 255, 255, 0.90) !important;
  font-weight: 600;
  font-size: 0.85rem;
}

/* Inputs escuros translúcidos (corrige contraste no Light Mode e Autofill) */
div[class*="st-key-auth_glass"] [data-testid="stTextInputRootElement"],
div[class*="st-key-auth_glass"] [data-baseweb="input"],
div[class*="st-key-auth_glass"] [data-baseweb="base-input"] {
  background-color: rgba(12, 32, 22, 0.82) !important;
  border: 1px solid rgba(255, 255, 255, 0.24) !important;
  border-radius: 12px !important;
}

div[class*="st-key-auth_glass"] [data-testid="stTextInputRootElement"] > div,
div[class*="st-key-auth_glass"] [data-baseweb="input"] > div,
div[class*="st-key-auth_glass"] [data-baseweb="base-input"] > div {
  background-color: transparent !important;
}

div[class*="st-key-auth_glass"] input {
  background-color: transparent !important;
  color: #ffffff !important;
  -webkit-text-fill-color: #ffffff !important;
  caret-color: #5ee08a !important;
  min-height: 46px;
  font-size: 16px !important; /* evita zoom automático no iOS */
}

div[class*="st-key-auth_glass"] input::placeholder {
  color: rgba(255, 255, 255, 0.50) !important;
  -webkit-text-fill-color: rgba(255, 255, 255, 0.50) !important;
}

div[class*="st-key-auth_glass"] input:-webkit-autofill,
div[class*="st-key-auth_glass"] input:-webkit-autofill:hover,
div[class*="st-key-auth_glass"] input:-webkit-autofill:focus {
  -webkit-text-fill-color: #ffffff !important;
  -webkit-box-shadow: 0 0 0 1000px #0c2016 inset !important;
  transition: background-color 5000s ease-in-out 0s;
}

div[class*="st-key-auth_glass"] [data-testid="stTextInputRootElement"] button {
  background: transparent !important;
  color: rgba(255, 255, 255, 0.85) !important;
}
div[class*="st-key-auth_glass"] [data-testid="stTextInputRootElement"] svg {
  fill: rgba(255, 255, 255, 0.85) !important;
}

/* Garante leitura escura caso o certificado validado seja exibido no cartão branco */
div[class*="st-key-auth_glass"] .sgea-certificate h2,
div[class*="st-key-auth_glass"] .sgea-certificate p {
  color: #1E242B !important;
}

/* Segmented control em modo vidro escuro */
div[class*="st-key-auth_glass"] [data-baseweb="button-group"] {
  background: rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 3px;
}
div[class*="st-key-auth_glass"] button[kind="segmented_control"],
div[class*="st-key-auth_glass"] button[kind="segmented_controlActive"] {
  border-radius: 10px !important;
  background-color: transparent !important;
  color: rgba(255, 255, 255, 0.88) !important;
  border: none !important;
}
div[class*="st-key-auth_glass"] button[kind="segmented_controlActive"] {
  background: rgba(94, 224, 138, 0.22) !important;
  color: #5ee08a !important;
  font-weight: 700 !important;
}

/* Botão principal largura total com gradiente solar-esmeralda */
div[class*="st-key-auth_glass"] [data-testid="stFormSubmitButton"],
div[class*="st-key-auth_glass"] [data-testid="stFormSubmitButton"] > button {
  width: 100% !important;
}
div[class*="st-key-auth_glass"] [data-testid="stFormSubmitButton"] > button {
  min-height: 50px !important;
  border: 0 !important;
  border-radius: 14px !important;
  font-weight: 700 !important;
  color: #04210f !important;
  background: linear-gradient(135deg, #5ee08a, #2fa24a) !important;
  transition: transform 0.18s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.18s ease !important;
}
div[class*="st-key-auth_glass"] [data-testid="stFormSubmitButton"] > button p,
div[class*="st-key-auth_glass"] [data-testid="stFormSubmitButton"] > button span {
  font-weight: 700 !important;
  color: #04210f !important;
}
div[class*="st-key-auth_glass"] [data-testid="stFormSubmitButton"] > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 10px 26px rgba(61, 220, 107, 0.36) !important;
}
div[class*="st-key-auth_glass"] [data-testid="stFormSubmitButton"] > button:active {
  transform: scale(0.98) !important;
}

div[class*="st-key-auth_glass"] .sgea-certificate {
  background: #ffffff !important;
  border: 2px solid #2F9E41 !important;
  border-radius: 16px !important;
  padding: 1.5rem !important;
  text-align: center !important;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28) !important;
}
div[class*="st-key-auth_glass"] .sgea-certificate h2,
div[class*="st-key-auth_glass"] .sgea-certificate p,
div[class*="st-key-auth_glass"] .sgea-certificate strong {
  color: #1E242B !important;
}
div[class*="st-key-auth_glass"] .sgea-cert-code {
  display: inline-block !important;
  margin-top: 0.85rem !important;
  padding: 0.42rem 1rem !important;
  border-radius: 8px !important;
  background: #1E242B !important;
  color: #F7AC1B !important;
  font-family: monospace !important;
  font-size: 1rem !important;
  font-weight: 700 !important;
  letter-spacing: 0.09em !important;
}
</style>
"""

HERO_HTML = """
<div class="hero-bg">
  <div class="poster p-desktop" style="background-image:url(/app/static/hero_desktop_poster.jpg)"></div>
  <div class="poster p-mobile"  style="background-image:url(/app/static/hero_mobile_poster.jpg)"></div>
  <video class="v-desktop" autoplay muted loop playsinline preload="auto"
         poster="/app/static/hero_desktop_poster.jpg">
    <source src="/app/static/hero_desktop.mp4" type="video/mp4">
  </video>
  <video class="v-mobile" autoplay muted loop playsinline preload="none"
         poster="/app/static/hero_mobile_poster.jpg">
    <source src="/app/static/hero_mobile.mp4" type="video/mp4">
  </video>
</div>
<div class="hero-shade"></div>
"""

HERO_HTML_JS = """
<div class="hero-bg">
  <div class="poster p-desktop" style="background-image:url(/app/static/hero_desktop_poster.jpg)"></div>
  <div class="poster p-mobile"  style="background-image:url(/app/static/hero_mobile_poster.jpg)"></div>
  <video id="hero-video" autoplay muted loop playsinline></video>
</div>
<div class="hero-shade"></div>
<script>
(function () {
  var v = document.getElementById('hero-video');
  if (!v) return;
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


def _render_video_background() -> None:
    if (STATIC_DIR / "hero_desktop.mp4").exists():
        try:
            st.html(HERO_HTML_JS, unsafe_allow_javascript=True)
        except TypeError:
            st.markdown(HERO_HTML, unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="hero-bg"></div><div class="hero-shade"></div>',
            unsafe_allow_html=True,
        )


def render_auth_view(
    auth_vm: AuthViewModel, dash_vm: DashboardViewModel
) -> None:
    st.markdown(AUTH_HERO_CSS, unsafe_allow_html=True)
    _render_video_background()

    if toast := auth_vm.pop_toast():
        st.toast(toast, icon=":material/check_circle:")

    st.markdown(
        """
        <div class="hero-chip"><i></i>IFNMG · Campus Janaúba</div>
        <h1 class="hero-title">Sistema de Gestão de <span class="accent">Eventos Acadêmicos</span></h1>
        <p class="hero-sub">IV Semana Integrada, minicursos, inscrições e certificados num só lugar.</p>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="auth_glass"):
        mode = (
            st.segmented_control(
                "Acesso ao portal",
                options=["Entrar", "Criar Conta", "Validar Certificado"],
                default="Entrar",
                key="auth_mode_seg",
                label_visibility="collapsed",
                width="stretch",
            )
            or "Entrar"
        )

        st.write("")

        if mode == "Entrar":
            with st.form("login_form", border=False):
                email = st.text_input(
                    "E-mail institucional ou pessoal",
                    placeholder="ana.agro@ifnmg.edu.br",
                )
                password = st.text_input(
                    "Senha",
                    type="password",
                    placeholder="••••••••",
                )
                if st.form_submit_button(
                    "Entrar",
                    icon=":material/login:",
                    width="stretch",
                ):
                    if auth_vm.login(email, password):
                        st.rerun()

            if auth_vm.error_message:
                st.error(auth_vm.error_message, icon=":material/error:")

        elif mode == "Criar Conta":
            with st.form("register_form", clear_on_submit=True, border=False):
                name = st.text_input("Nome completo", placeholder="Seu nome")
                reg_email = st.text_input("E-mail", placeholder="voce@ifnmg.edu.br")
                reg_password = st.text_input(
                    "Senha (mín. 6 caracteres)",
                    type="password",
                    placeholder="••••••••",
                )
                if st.form_submit_button(
                    "Cadastrar como Participante",
                    icon=":material/person_add:",
                    width="stretch",
                ):
                    if auth_vm.register(name, reg_email, reg_password):
                        st.rerun()

            if auth_vm.error_message:
                st.error(auth_vm.error_message, icon=":material/error:")

        else:
            st.caption(
                "Verificação pública de autenticidade. "
                "Digite o código impresso no certificado:"
            )
            with st.form("verify_cert_form", border=False):
                code = st.text_input(
                    "Código do certificado", placeholder="Ex.: SGEA-1A2B3C4D"
                )
                verify_sub = st.form_submit_button(
                    "Validar Autenticidade",
                    icon=":material/verified:",
                    width="stretch",
                )
            if verify_sub and code.strip():
                cert = dash_vm.verify_certificate(code)
                if cert:
                    st.markdown('<div style="text-align:center;margin:0.4rem 0 0.7rem;"><span style="display:inline-flex;align-items:center;gap:6px;padding:0.32rem 0.9rem;border-radius:999px;background:rgba(94,224,138,0.18);color:#5ee08a;font-size:0.82rem;font-weight:700;border:1px solid rgba(94,224,138,0.35);">✅ Certificado Autêntico e Válido</span></div>', unsafe_allow_html=True)
                    render_certificate_card(cert)
                elif err := dash_vm.pop_error():
                    st.error(err, icon=":material/error:")
