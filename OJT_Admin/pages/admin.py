import reflex as rx
from OJT_Admin.states.admin_state import AdminState
from OJT_Admin.styles.button_style import button_style
from OJT_Admin.components.admin_table import admin_table


button_style = {
    "transition": "all 0.2s ease-in-out",
    "_hover": {
        "transform": "scale(1.05)",
        "box_shadow": "0 0 12px rgba(255,255,255,0.3)",
    }
}


def confirmation_dialog():
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(
                    AdminState.action_to_confirm == "save",
                    "Confirm Save",
                    "Confirm Delete"
                )
            ),
            rx.dialog.description(
                rx.cond(
                    AdminState.action_to_confirm == "save",
                    "Are you sure you want to save the changes for this user?",
                    "Are you sure you want to permanently delete this user?"
                )
            ),
            rx.flex(
                rx.button("Cancel", on_click=AdminState.cancel_action,
                          color_scheme="gray", variant="soft", style=button_style),
                rx.button(
                    rx.cond(
                        AdminState.action_to_confirm == "save",
                        "Save",
                        "Delete"
                    ),
                    on_click=AdminState.execute_action,
                    color_scheme=rx.cond(
                        AdminState.action_to_confirm == "save",
                        "green",
                        "red"
                    ),
                    loading=AdminState.is_loading,
                    style=button_style,
                ),
                justify="end",
                gap="3"
            )
        ),
        open=AdminState.show_confirm_dialog,
    )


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


def notification_toast():
    return rx.cond(
        AdminState.show_notification,
        rx.box(
            rx.text(
                AdminState.notification_message,
                color=rx.cond(
                    AdminState.notification_type == "success",
                    "#00ff99",
                    "#ff4d4d"
                ),
                font_weight="bold",
                font_size="1rem"
            ),
            position="fixed",
            top="90px",
            right="30px",
            padding="1rem 1.5rem",
            background="rgba(20,20,20,0.95)",
            border_radius="8px",
            border="1px solid #333",
            box_shadow="0 4px 12px rgba(0,0,0,0.5)",
            z_index="999",
            transition="opacity 0.4s ease-in-out",
            on_click=AdminState.close_notification,
            cursor="pointer",
        ),
    )


def admin_dashboard():
    navbar = rx.hstack(
        rx.link("Users", href="/admin", color="#fff", font_weight="bold",
                padding="0.5rem 1rem", border_radius="8px",
                background="#333",
                _hover={"background": "#444"}),
        rx.link("Analytics", href="/analytics", color="#fff", font_weight="bold",
                padding="0.5rem 1rem", border_radius="8px",
                _hover={"background": "#333"}),
        spacing="4",
        align="center"
    )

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
        top="0px",
        left="0px",
        right="0px",
        height="80px",
        padding="1.5rem 3rem",
        background="#1a1a1a",
        border_bottom="2px solid #333",
        z_index="100",
        box_shadow="0 2px 6px rgba(0,0,0,0.3)"
    )

    content = rx.box(
        rx.vstack(
            rx.box(height="100px"),
            rx.cond(AdminState.error != "", rx.text(AdminState.error, color="red")),
            admin_table(),  # ✅ from separate file
            spacing="6",
            align="center",
        ),
    )

    return rx.box(
        header,
        content,
        confirmation_dialog(),
        logout_confirmation_dialog(),
        notification_toast(),
    )
