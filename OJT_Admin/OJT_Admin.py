import reflex as rx
from OJT_Admin.pages.login import login_page
from OJT_Admin.pages.admin import admin_dashboard
from OJT_Admin.pages.analytics import analytics_dashboard
from OJT_Admin.states.admin_state import AdminState

# Define the app pages.
app = rx.App()

# Page routes with custom browser tab titles
app.add_page(login_page, route="/", title="Pixel Pip & Peels | Login")
app.add_page(admin_dashboard, route="/admin", title="Pixel Pip & Peels | Admin Panel")
app.add_page(analytics_dashboard, route="/analytics", title="Pixel Pip & Peels | Analytics Dashboard")
