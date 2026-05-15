import reflex as rx
from OJT_Admin.states.admin_state import AdminState

def monthly_users_chart():
    """Display a bar chart showing users per month with hover percentages"""
    return rx.vstack(
        rx.heading("Users Per Month", size="4", color="white", mb=4),
        rx.card(
            rx.recharts.bar_chart(
                rx.recharts.tooltip(
                    formatter=(
                        "(value, name, props) => "
                        "[`${value} users (${((value / AdminState.total_users) * 100).toFixed(2)}%)`, name]"
                    )
                ),
                rx.recharts.bar(
                    data_key="count",
                    fill="#4ade80",
                    radius=[4, 4, 0, 0],
                ),
                rx.recharts.x_axis(data_key="month", tick_line=False, axis_line=False),
                rx.recharts.y_axis(tick_line=False, axis_line=False),
                rx.recharts.cartesian_grid(vertical=False, stroke_dasharray="3 3"),
                data=AdminState.monthly_users_data,
                height=300,
            ),
            background="rgba(40, 40, 40, 0.9)",
            border="1px solid #333",
            width="100%",
            padding="1rem",
            border_radius="10px",
            box_shadow="0 4px 10px rgba(0,0,0,0.4)",
        ),
        width="100%",
        align="center",
    )


def analytics_content():
    """Main analytics data section"""
    return rx.vstack(
        rx.heading("📊 Analytics Dashboard", size="6", color="white", mb=6),
        rx.card(
            rx.vstack(
                rx.text("Total Users", color="#bbb", size="4", font_weight="bold"),
                rx.heading(
                    AdminState.total_users,
                    size="8",
                    color="white",
                    font_weight="bold",
                ),
                align="center",
                spacing="2",
            ),
            background="rgba(40, 40, 40, 0.9)",
            border="1px solid #333",
            padding="3rem",
            width="400px",
            mb=6,
            border_radius="10px",
            box_shadow="0 4px 10px rgba(0,0,0,0.4)",
        ),
        rx.box(
            monthly_users_chart(),
            width="90%",
            max_width="1000px",
        ),
        align="center",
        spacing="6",
        width="100%",
    )
