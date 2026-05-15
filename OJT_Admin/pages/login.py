import reflex as rx
from OJT_Admin.states.admin_state import AdminState

def login_page():
    """The main login page view for the admin panel."""
    return rx.center(
        rx.vstack(
            rx.heading("PIXEL PIPS & PEELS"),
            rx.input(placeholder="Email", on_change=AdminState.set_email),
            rx.input(placeholder="Password", type="password", on_change=AdminState.set_password),
            rx.button("Login", on_click=AdminState.login),
            rx.cond(AdminState.error != "", rx.text(AdminState.error, color="red")),
            spacing="4",
            padding="2rem"
        ),
        height="100vh"
    )
