import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
from db.connection import get_engine

# Import page layouts
from pages import sales, customer, product, marketing

# Use Bootstrap RTL theme
external_stylesheets = [dbc.themes.BOOTSTRAP]

app = dash.Dash(
    __name__,
    suppress_callback_exceptions=True,
    external_stylesheets=external_stylesheets,
    title="داشبورد دیدنگار"
)
server = app.server  # for deployment (e.g., with Gunicorn)

app.layout = html.Div([
    dbc.Container([
        html.H1("📊 داشبورد کسب‌وکار دیدنگار", className="text-center my-4"),

        dcc.Tabs([
            dcc.Tab(label='📈 فروش و درآمد', value='sales', children=sales.layout, className='tab'),
            dcc.Tab(label='👥 رفتار مشتریان', value='customer', children=customer.layout, className='tab'),
            dcc.Tab(label='📦 عملکرد محصولات', value='product', children=product.layout, className='tab'),
            dcc.Tab(label='📣 بازاریابی و تبلیغات', value='marketing', children=marketing.layout, className='tab'),
        ], colors={"background": "#f8f9fa", "border": "#dee2e6", "primary": "#0d6efd"})
    ])
])

if __name__ == "__main__":
    app.run(debug=True)
