import reflex as rx
from OJT_Admin.states.admin_state import AdminState
from OJT_Admin.styles.button_style import button_style


# --- Sort Icon ---
def sort_icon(field):
    return rx.cond(
        AdminState.sort_field == field,
        rx.cond(
            AdminState.sort_order == "asc",
            rx.text("⬆️", font_size="0.9rem"),
            rx.text("⬇️", font_size="0.9rem"),
        ),
        rx.text("⇅", font_size="0.9rem", color="#777")
    )

# --- Sortable Header ---
def sortable_header(label, field, width):
    return rx.hstack(
        rx.text(label, font_weight="bold", font_size="1.1rem"),
        sort_icon(field),
        on_click=lambda: AdminState.toggle_sort(field),
        width=width,
        justify="center",
        align="center",
        cursor="pointer",
        _hover={"color": "#00ffff"},
    )

# --- Table Body Rows ---
def render_row(user):
    uid = user["uid"]
    is_editing = AdminState.editing_user.contains(uid)
    return rx.hstack(
        rx.text(user["username"], width="20%", text_align="center"),
        *[
            rx.cond(
                is_editing,
                rx.input(
                    default_value=user[key].to_string(),
                    on_change=lambda val, k=key: AdminState.update_edit(user["uid"], k, val),
                    width="13%",
                    text_align="center"
                ),
                rx.text(user[key], width="13%", text_align="center")
            )
            for key in ["dice", "eggs", "energy", "food", "seeds"]
        ],
        rx.vstack(
            rx.cond(
                is_editing,
                rx.hstack(
                    rx.button("Save 💾", on_click=AdminState.confirm_save(user["uid"]),
                              color_scheme="green", size="2", width="50%", style=button_style),
                    rx.button("Cancel ❌", on_click=AdminState.cancel_edit(user["uid"]),
                              color_scheme="gray", size="2", width="50%", style=button_style),
                ),
                rx.button("ᴇᴅɪᴛ 📝", on_click=AdminState.start_edit(user["uid"]),
                          color_scheme="blue", size="2", width="100%", style=button_style),
            ),
            rx.button("ᴅᴇʟᴇᴛᴇ 🗑️", on_click=AdminState.confirm_delete(user["uid"]),
                      color_scheme="red", size="2", width="100%", style=button_style),
            width="15%",
            spacing="1"
        ),
        padding="1rem",
        background="rgba(26,26,26,0.9)",
        border_bottom="1px solid #333",
        width="100%",
        spacing="4"
    )

# --- Search Bar ---
def search_bar():
    return rx.hstack(
        rx.input(
            placeholder="ꜱᴇᴀʀᴄʜ ᴜꜱᴇʀɴᴀᴍᴇ...",
            value=AdminState.search_query,
            on_change=lambda val: AdminState.set_search_query(val),
            width="100%",
            background="#2c2c2c",
            color="#e0e0e0",
            border="1px solid #444",
            border_radius="8px",
            padding="0.5rem"
        ),
        justify="center",
        padding="1rem",
        background="#222",
        border_bottom="2px solid #444",
        width="100%"
    )

# --- Table Header ---
def table_header():
    return rx.hstack(
        sortable_header("ᴜꜱᴇʀɴᴀᴍᴇ 👥", "username", "20%"),
        sortable_header("ᴅɪᴄᴇ 🎲", "dice", "13%"),
        sortable_header("ᴇɢɢꜱ 🥚", "eggs", "13%"),
        sortable_header("ᴇɴᴇʀɢʏ ⚡", "energy", "13%"),
        sortable_header("ꜰᴏᴏᴅ 🍖", "food", "13%"),
        sortable_header("ꜱᴇᴇᴅꜱ 🌱", "seeds", "13%"),
        rx.text("ᴀᴄᴛɪᴏɴꜱ 🎬", font_weight="bold", font_size="1.1rem",
                width="15%", text_align="center"),
        padding="1rem",
        background="#2c2c2c",
        border_bottom="2px solid #444",
        width="100%",
        spacing="4"
    )

# --- Scrollable Body ---
def scrollable_table_body():
    return rx.box(
        rx.foreach(AdminState.filtered_users, render_row),
        overflow_y="auto",
        height="60vh",
        width="100%",
        style={
            "scrollbar-width": "thin",
            "scrollbar-color": "#555 #222",
        },
        _webkit_scrollbar={
            "width": "8px",
        },
        _webkit_scrollbar_thumb={
            "background": "#555",
            "border-radius": "4px",
        },
        _webkit_scrollbar_track={
            "background": "#222",
        },
    )

# --- Main Table Component ---
def admin_table():
    return rx.box(
        rx.vstack(
            search_bar(),
            table_header(),
            scrollable_table_body(),
            spacing="0"
        ),
        width="100%",
        max_width="1200px",
        margin="0 auto",
        border="1px solid #333",
        border_radius="10px",
        background="rgba(24,24,24,0.85)",
        box_shadow="0 6px 16px rgba(0,0,0,0.4)"
    )
