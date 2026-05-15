import reflex as rx

config = rx.Config(
    app_name="OJT_Admin",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ],
)