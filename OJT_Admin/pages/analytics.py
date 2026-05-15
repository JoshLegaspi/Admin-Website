import reflex as rx
from OJT_Admin.states.admin_state import AdminState
from OJT_Admin.styles.button_style import button_style
from OJT_Admin.components.analytics_content import analytics_content  # ✅ separated content


def logout_confirmation_dialog():
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Confirm Logout"),
            rx.dialog.description("Are you sure you want to log out?"),
            rx.flex(
                rx.button("Cancel", on_click=AdminState.cancel_logout,
                          color_scheme="gray", style=button_style),
                rx.button("Logout", on_click=AdminState.logout,
                          color_scheme="red", style=button_style),
                justify="end",
                gap="3"
            )
        ),
        open=AdminState.show_logout_confirm_dialog,
    )


def analytics_dashboard():
    """Main analytics dashboard page (navbar + content container)"""

    # Navbar links
    navbar = rx.hstack(
        rx.link("Users", href="/admin", color="#fff", font_weight="bold",
                padding="0.5rem 1rem", border_radius="8px",
                _hover={"background": "#333"}),
        rx.link("Analytics", href="/analytics", color="#fff", font_weight="bold",
                padding="0.5rem 1rem", border_radius="8px",
                background="#333", _hover={"background": "#333"})
    )

    # Header bar
    header = rx.box(
        rx.hstack(
            rx.heading("ᴘɪxᴇʟ ᴘɪᴘ & ᴘᴇᴇʟꜱ", size="4", font_weight="bold", color="#ffffff"),
            rx.spacer(),
            navbar,
            rx.spacer(),
            rx.button("Logout", on_click=AdminState.confirm_logout,
                      color_scheme="red", variant="solid", style=button_style)
        ),
        position="fixed",
        top="0",
        left="0",
        right="0",
        height="80px",
        padding="1.5rem 3rem",
        background="#1a1a1a",
        border_bottom="2px solid #333",
        z_index="100",
        box_shadow="0 2px 6px rgba(0,0,0,0.3)"
    )

    # Page content area
    content = rx.box(
        analytics_content(),  # ✅ loaded from components file
        padding_top="120px",
        padding_bottom="4rem",
        min_height="100vh",
        width="100%",
        background="#1a1a1a"
    )

    # Combine all
    return rx.box(
        header,
        rx.box(
            content,
            overflow_y="scroll",
            height="100vh",
            width="100vw",
            style={
                "scrollbar-width": "none",
                "-ms-overflow-style": "none",
            },
            _webkit_scrollbar={"display": "none"},
        ),
        logout_confirmation_dialog(),
        background_color="#1a1a1a",
    )
