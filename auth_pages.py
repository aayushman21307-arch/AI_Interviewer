import streamlit as st

from services.auth_service import AuthenticationService


_AUTH_STYLES = """
<style>
[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], footer { display: none !important; }
[data-testid="stMainBlockContainer"] {
    max-width: 1120px !important;
    padding: 2rem 1.5rem 3rem !important;
}
.auth-brand { display:flex; align-items:center; gap:10px; margin-bottom:42px; color:#0f172a; font-size:15px; font-weight:600; letter-spacing:-.03em; }
.auth-brand-mark { display:grid; width:36px; height:36px; place-items:center; border-radius:11px; color:white; background:#2563eb; box-shadow:0 5px 14px rgba(37,99,235,.2); }
.auth-brand-mark svg { width:22px; height:22px; fill:none; stroke:currentColor; stroke-width:1.7; stroke-linecap:round; stroke-linejoin:round; }
.auth-brand strong { font-weight:750; }
.auth-promo { display:flex; min-height:525px; flex-direction:column; overflow:hidden; border-radius:16px; padding:38px; color:white; background:linear-gradient(145deg,#123d96 0%,#1d4ed8 100%); box-shadow:0 20px 55px rgba(29,78,216,.17); }
.auth-promo-kicker { color:#c5d9ff; font-size:9px; font-weight:750; letter-spacing:.14em; }
.auth-promo h2 { max-width:390px; margin:18px 0 12px; color:white; font-size:35px; font-weight:680; letter-spacing:-.055em; line-height:1.14; }
.auth-promo p { max-width:380px; margin:0; color:#d5e2fb; font-size:12px; line-height:1.8; }
.auth-promo-list { display:grid; gap:13px; margin-top:30px; }
.auth-promo-list span { display:flex; align-items:center; gap:10px; color:#e6efff; font-size:10px; }
.auth-promo-check { display:grid; width:19px; height:19px; place-items:center; border:1px solid rgba(220,234,255,.35); border-radius:50%; color:white; font-size:9px; }
.auth-preview { margin-top:auto; border:1px solid rgba(224,236,255,.22); border-radius:10px; padding:13px; background:rgba(8,32,87,.21); }
.auth-preview-top { display:flex; justify-content:space-between; color:#dce9ff; font-size:8px; font-weight:650; }
.auth-preview-bar { height:4px; margin-top:12px; overflow:hidden; border-radius:4px; background:rgba(255,255,255,.19); }
.auth-preview-bar i { display:block; width:62%; height:100%; border-radius:inherit; background:#a8c8ff; }
.auth-panel-title { margin:0 0 4px; color:#0f172a; font-size:24px; font-weight:700; letter-spacing:-.045em; }
.auth-panel-copy { margin:0 0 20px; color:#64748b; font-size:11px; line-height:1.7; }
.auth-form-note { margin-top:9px; color:#8794a6; font-size:9px; }
.auth-inline-link { margin-top:16px; color:#64748b; font-size:10px; text-align:center; }
.auth-inline-link a, .auth-back-link { color:#2563eb; font-weight:700; text-decoration:none; }
.auth-inline-link a:hover, .auth-back-link:hover { text-decoration:underline; }
.auth-back-link { display:inline-block; margin-bottom:20px; font-size:10px; }
.auth-demo-label { margin:15px 0 5px; color:#8a97a8; font-size:9px; text-align:center; }
.auth-divider { display:flex; align-items:center; gap:10px; margin:18px 0 10px; color:#94a0af; font-size:8px; }
.auth-divider::before, .auth-divider::after { height:1px; flex:1; background:#e8edf3; content:""; }
div[data-testid="stTextInput"] label { color:#344258 !important; font-size:10px !important; font-weight:650 !important; }
div[data-testid="stTextInput"] input { min-height:42px; border-color:#dce4ef; border-radius:7px; font-size:12px; }
div[data-testid="stTextInput"] input:focus { border-color:#2563eb; box-shadow:0 0 0 1px #2563eb; }
div[data-testid="stFormSubmitButton"] button, div[data-testid="stButton"] button { min-height:42px; border-radius:7px; font-size:11px; font-weight:650; }
div[data-testid="stFormSubmitButton"] button[kind="primary"] { border-color:#2563eb; color:white; background:#2563eb; }
div[data-testid="stFormSubmitButton"] button[kind="primary"]:hover { border-color:#1d4ed8; background:#1d4ed8; }
div[data-testid="stButton"] button { border-color:#dce4ef; color:#1e293b; background:white; }
div[data-testid="stButton"] button:hover { border-color:#b8c9e2; color:#1d4ed8; }
@media (max-width: 760px) {
    [data-testid="stMainBlockContainer"] { padding:1.2rem 1rem 2rem !important; }
    .auth-brand { margin-bottom:24px; }
    .auth-promo { min-height:0; padding:26px; }
    .auth-promo h2 { font-size:29px; }
    .auth-preview { margin-top:24px; }
}
</style>
"""


def render_login_page(auth_service: AuthenticationService) -> None:
    _render_styles()
    _render_brand()
    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        _render_promo()

    with right:
        st.markdown('<a class="auth-back-link" href="?home=1">← Back to home</a>', unsafe_allow_html=True)
        st.markdown('<h1 class="auth-panel-title">Welcome back</h1>', unsafe_allow_html=True)
        st.markdown(
            '<p class="auth-panel-copy">Sign in to continue your interview preparation.</p>',
            unsafe_allow_html=True,
        )
        with st.form("login_form", clear_on_submit=False):
            email = st.text_input("Email address", placeholder="you@example.com")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button(
                "Log in",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            account = auth_service.authenticate(email, password)
            if account is None:
                st.error("Email or password is incorrect.")
            else:
                st.session_state["authenticated_user"] = account.email
                _navigate_to("dashboard")

        st.markdown(
            '<div class="auth-inline-link">New to AI Interviewer? '
            '<a href="?auth=signup">Create an account</a></div>'
            '<div class="auth-divider">OR</div>',
            unsafe_allow_html=True,
        )
        if st.button("Try demo without an account", use_container_width=True):
            _navigate_to("demo")


def render_signup_page(auth_service: AuthenticationService) -> None:
    _render_styles()
    _render_brand()
    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        _render_promo()

    with right:
        st.markdown('<a class="auth-back-link" href="?home=1">← Back to home</a>', unsafe_allow_html=True)
        st.markdown('<h1 class="auth-panel-title">Create your account</h1>', unsafe_allow_html=True)
        st.markdown(
            '<p class="auth-panel-copy">Create an account to access your interview practice.</p>',
            unsafe_allow_html=True,
        )
        with st.form("signup_form", clear_on_submit=False):
            email = st.text_input("Email address", placeholder="you@example.com")
            password = st.text_input("Create password", type="password", placeholder="At least 8 characters")
            confirm_password = st.text_input("Confirm password", type="password", placeholder="Re-enter your password")
            submitted = st.form_submit_button(
                "Create account",
                type="primary",
                use_container_width=True,
            )

        st.markdown(
            '<div class="auth-form-note">Use 8 or more characters. Your email is stored locally; your password is stored as a salted hash.</div>',
            unsafe_allow_html=True,
        )
        if submitted:
            if password != confirm_password:
                st.error("The passwords do not match.")
            else:
                try:
                    account = auth_service.create_account(email, password)
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    st.session_state["authenticated_user"] = account.email
                    _navigate_to("dashboard")

        st.markdown(
            '<div class="auth-inline-link">Already have an account? '
            '<a href="?auth=login">Log in</a></div>',
            unsafe_allow_html=True,
        )


def _render_styles() -> None:
    st.markdown(_AUTH_STYLES, unsafe_allow_html=True)


def _render_brand() -> None:
    st.markdown(
        """
        <a class="auth-brand" href="?home=1" aria-label="AI Interviewer home">
          <span class="auth-brand-mark" aria-hidden="true">
            <svg viewBox="0 0 24 24"><path d="M12 15.5a3.5 3.5 0 0 0 3.5-3.5V6a3.5 3.5 0 0 0-7 0v6a3.5 3.5 0 0 0 3.5 3.5Z"/><path d="M19 10.5V12a7 7 0 0 1-14 0v-1.5M12 19v3m-4 0h8"/></svg>
          </span>
          <span>AI <strong>Interviewer</strong></span>
        </a>
        """,
        unsafe_allow_html=True,
    )


def _render_promo() -> None:
    st.markdown(
        """
        <section class="auth-promo">
          <span class="auth-promo-kicker">AI INTERVIEWER</span>
          <h2>Make your next interview feel more familiar.</h2>
          <p>Practise with a role-aware AI interviewer and get thoughtful feedback to guide what you work on next.</p>
          <div class="auth-promo-list">
            <span><i class="auth-promo-check">✓</i> Video and text interview practice</span>
            <span><i class="auth-promo-check">✓</i> Feedback on your answers</span>
            <span><i class="auth-promo-check">✓</i> A clearer next step for your skills</span>
          </div>
          <div class="auth-preview">
            <div class="auth-preview-top"><span>Practice session</span><span>Python Developer</span></div>
            <div class="auth-preview-bar"><i></i></div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def _navigate_to(route: str) -> None:
    st.query_params.clear()
    if route == "dashboard":
        st.query_params["dashboard"] = "1"
    else:
        st.query_params[route] = "1"
    st.rerun()
