"""Sales Analytics Dashboard Module

This module provides a comprehensive sales analytics dashboard for an e-commerce platform.
It includes visualizations for key metrics, sales trends, product/category analysis,
customer behavior, and recent purchase data.
"""

# Standard library imports
import io
import logging

# Third-party imports
import dash
from dash import dcc, html, Input, Output, callback, dash_table, no_update
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Local application imports
from db.connection import get_engine
from db.queries import (
    get_monthly_sales,
    get_average_order_value,
    get_top_selling_products,
    get_coupon_effectiveness,
    get_repeat_purchase_rate,
    get_customer_clv,
    get_available_years,
    get_top_categories_by_month,
    get_product_attributes_popularity,
    get_recent_purchases,
)
from core.common_styling_constants import (
    FONT_FAMILY,
    PRIMARY_COLOR,
    SECONDARY_COLOR,
    NEUTRAL_COLOR,
    GRID_COLOR,
    PLOT_BG,
    PAPER_BG,
)
from components.metrics import metric_card, loading_card


# Initialize logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.ERROR)
handler = logging.StreamHandler()
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

# Initialize database engine
try:
    DB_ENGINE = get_engine()
    logger.info("Database engine initialized successfully")
except Exception as e:  # pylint: disable=broad-except
    logger.error("Failed to initialize database engine: %s", str(e))
    DB_ENGINE = None

# Get available years (Gregorian)
try:
    years_data = get_available_years(DB_ENGINE) if DB_ENGINE else pd.DataFrame()
    years = years_data["year"].astype(int).tolist() if not years_data.empty else []
    logger.info("Retrieved available years: %s", years)
except Exception as e:  # pylint: disable=broad-except
    logger.error("Failed to get available years: %s", str(e))
    years = []

layout = html.Div(
    [
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.Label("سال", style={"marginRight": "10px"}),
                            dcc.Dropdown(
                                id="sales-year-filter",
                                options=[
                                    {"label": str(y), "value": y}
                                    for y in sorted(years, reverse=True)
                                ],
                                placeholder="انتخاب سال",
                                value=years[-1],
                                clearable=False,
                                style={"direction": "rtl"},
                            ),
                        ],
                        style={
                            "marginBottom": "20px",
                            "width": "200px",
                            "display": "inline-block",
                            "verticalAlign": "top",
                        },
                    ),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
            ],
            className="mb-4 g-2",
        ),
        # Key Metrics Row
        dbc.Row(
            [
                dbc.Col(
                    loading_card("total-revenue-card", "درآمد کل"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("aov-card", "میانگین ارزش سفارش"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("repeat-rate-card", "نرخ خرید مجدد"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("coupon-card", "تخفیف اعمال شده"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
            ],
            className="mb-4 g-2",
        ),
        # Sales Trends
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="monthly-sales-chart", config={"displayModeBar": False}
                        ),
                        className="chart-container",
                        style={
                            "borderRadius": "8px",
                            "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                            "padding": "15px",
                        },
                    ),
                    width=12,
                    className="mb-4",
                ),
            ]
        ),
        # Categories Section
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="top-categories-chart", config={"displayModeBar": False}
                        ),
                        className="chart-container",
                        style={
                            "borderRadius": "8px",
                            "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                            "padding": "15px",
                        },
                    ),
                    width=12,
                    className="mb-4",
                ),
            ]
        ),
        # Products Section
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="top-products-chart", config={"displayModeBar": False}
                        ),
                        className="chart-container",
                        style={
                            "borderRadius": "8px",
                            "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                            "padding": "15px",
                        },
                    ),
                    width=12,
                    lg=8,
                    md=12,
                    sm=12,
                    className="mb-4",
                ),
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="product-attributes-chart",
                            config={"displayModeBar": False},
                        ),
                        className="chart-container",
                        style={
                            "borderRadius": "8px",
                            "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                            "padding": "15px",
                        },
                    ),
                    width=12,
                    lg=4,
                    md=12,
                    sm=12,
                    className="mb-4",
                ),
            ],
            className="g-2",
        ),
        # Customer Analysis
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="cohort-analysis-chart", config={"displayModeBar": False}
                        ),
                        className="chart-container",
                        style={
                            "borderRadius": "8px",
                            "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                            "padding": "15px",
                        },
                    ),
                    width=12,
                    lg=6,
                    md=12,
                    sm=12,
                    className="mb-4",
                ),
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="clv-distribution-chart",
                            config={"displayModeBar": False},
                        ),
                        className="chart-container",
                        style={
                            "borderRadius": "8px",
                            "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                            "padding": "15px",
                        },
                    ),
                    width=12,
                    lg=6,
                    md=12,
                    sm=12,
                    className="mb-4",
                ),
            ],
            className="g-2",
        ),
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.H4("آخرین خریدها", className="mb-3"),
                            dbc.Row(
                                [
                                    dbc.Col(
                                        dcc.Input(
                                            id="recent-purchases-limit",
                                            type="number",
                                            min=1,
                                            max=100,
                                            value=10,
                                            style={"width": "80px"},
                                        ),
                                        width=2,
                                    ),
                                    dbc.Col(
                                        html.Label("تعداد رکوردها"),
                                        width=2,
                                        className="d-flex align-items-center",
                                    ),
                                    dbc.Col(
                                        html.A(
                                            "خروجی اکسل",
                                            id="btn-export-recent-purchases",
                                            className="btn btn-success",
                                            style={"color": "white"},
                                        ),
                                        width=2,
                                    ),
                                    dcc.Download(id="download-recent-purchases"),
                                ],
                                className="mb-3 g-2",
                            ),
                            dash_table.DataTable(
                                id="recent-purchases-table",
                                columns=[
                                    {"name": "شماره سفارش", "id": "order_id"},
                                    {"name": "تاریخ خرید", "id": "purchase_date"},
                                    {"name": "مشتری", "id": "customer_name"},
                                    {"name": "ایمیل", "id": "email"},
                                    {"name": "تلفن", "id": "phone"},
                                    {"name": "محصولات", "id": "products"},
                                    {
                                        "name": "مبلغ کل (تومان)",
                                        "id": "total_amount",
                                        "type": "numeric",
                                        "format": {"specifier": ",.0f"},
                                    },
                                ],
                                style_table={"overflowX": "auto"},
                                style_cell={
                                    "textAlign": "right",
                                    "fontFamily": FONT_FAMILY,
                                    "padding": "10px",
                                    "minWidth": "100px",
                                },
                                style_header={
                                    "backgroundColor": PRIMARY_COLOR,
                                    "color": "white",
                                    "fontWeight": "bold",
                                },
                                style_data_conditional=[
                                    {
                                        "if": {"row_index": "odd"},
                                        "backgroundColor": "rgb(248, 248, 248)",
                                    }
                                ],
                                page_size=10,
                            ),
                        ],
                        className="chart-container",
                        style={
                            "borderRadius": "8px",
                            "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                            "padding": "15px",
                        },
                    ),
                    width=12,
                )
            ],
            className="mt-4",
        ),
        # Hidden div to store intermediate data
        dcc.Store(id="sales-data-store"),
    ],
    style={"overflowX": "hidden", "padding": "15px"},
)


@callback(Output("sales-data-store", "data"), Input("sales-year-filter", "value"))
def update_sales_data(selected_year):
    """
    Cache all data needed for the sales dashboard page.

    Fetches various sales metrics from the database based on the selected year
    and stores them in a dcc.Store component for use in other callbacks.

    Args:
        selected_year (int): The year selected in the filter dropdown

    Returns:
        dict: Dictionary containing cached data for:
            - monthly_sales
            - aov (average order value)
            - top_products
            - coupon_stats
            - repeat_rate
            - clv_data (customer lifetime value)
            - top_categories
    """

    if not DB_ENGINE:
        logger.error("Database engine not available in update_sales_data")
        return {}

    if not selected_year:
        logger.warning("No year selected in update_sales_data")
        return {}

    try:
        data = {
            "monthly_sales": get_monthly_sales(DB_ENGINE, selected_year).to_dict(
                "records"
            ),
            "aov": get_average_order_value(DB_ENGINE, selected_year).to_dict("records"),
            "top_products": get_top_selling_products(DB_ENGINE, selected_year).to_dict(
                "records"
            ),
            "coupon_stats": get_coupon_effectiveness(DB_ENGINE, selected_year).to_dict(
                "records"
            ),
            "repeat_rate": get_repeat_purchase_rate(DB_ENGINE, selected_year).to_dict(
                "records"
            ),
            "clv_data": get_customer_clv(DB_ENGINE).to_dict("records"),
            "top_categories": get_top_categories_by_month(
                DB_ENGINE, selected_year
            ).to_dict("records"),
        }
        logger.info("Successfully cached sales data for year %s", selected_year)
        return data
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error in update_sales_data: %s", str(e))
        return {}


@callback(
    Output("total-revenue-card", "children"),
    Output("aov-card", "children"),
    Output("repeat-rate-card", "children"),
    Output("coupon-card", "children"),
    Input("sales-data-store", "data"),
)
def update_metrics(data):
    """
    Update the key metrics cards with sales data.

    Calculates and displays:
        1. Total revenue
        2. Average order value (AOV)
        3. Repeat purchase rate
        4. Total coupon discounts applied

    Args:
        data (dict): Cached sales data from dcc.Store

    Returns:
        tuple: Four dbc.Col components containing metric cards
    """

    if not data:
        logger.warning("No data available in update_metrics")
        return [loading_card()] * 4  # Return loading state

    try:
        total_revenue = sum(item["net_total"] for item in data["monthly_sales"])
        aov = data["aov"][0]["aov"] if data["aov"] else 0
        repeat_rate = (
            data["repeat_rate"][0]["repeat_rate"] if data["repeat_rate"] else 0
        )
        coupon_discount = (
            data["coupon_stats"][0]["total_discount"] if data["coupon_stats"] else 0
        )

        return [
            metric_card("درآمد کل", f"{total_revenue:,.0f} تومان", "#28a745"),
            metric_card("میانگین ارزش سفارش", f"{aov:,.0f} تومان", "#17a2b8"),
            metric_card("نرخ خرید مجدد", f"{repeat_rate}%", "#ffc107"),
            metric_card("تخفیف اعمال شده", f"{coupon_discount:,.0f} تومان", "#dc3545"),
        ]
    except KeyError as e:
        logger.error("Missing key in data dictionary: %s", str(e))
        return [metric_card("خطا", "داده ناقص", "#dc3545")] * 4
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error in update_metrics: %s", str(e))
        return [metric_card("خطا", "خطای سیستمی", "#dc3545")] * 4


@callback(Output("monthly-sales-chart", "figure"), Input("sales-data-store", "data"))
def update_monthly_sales_chart(data):
    """
    Update the monthly sales trend chart.

    Creates a line chart showing sales trends over months in the selected year.

    Args:
        data (dict): Cached sales data from dcc.Store

    Returns:
        go.Figure: Plotly figure object for the line chart
    """
    if not data or not data.get("monthly_sales"):
        logger.warning("No monthly sales data available for chart")
        return go.Figure()

    try:
        df = pd.DataFrame(data["monthly_sales"])
        df["month"] = df["month"].apply(lambda x: x[:7])

        fig = px.line(
            df,
            x="month",
            y="net_total",
            labels={"net_total": "مبلغ فروش", "month": "ماه"},
            markers=True,
            line_shape="spline",
        )

        # Apply styling
        fig.update_layout(
            title={
                "text": "روند فروش ماهانه",
                "x": 0.5,
                "font": {"size": 18, "family": FONT_FAMILY},
            },
            font={"family": FONT_FAMILY, "size": 13, "color": NEUTRAL_COLOR},
            margin={"t": 60, "b": 50, "l": 60, "r": 40, "pad": 10},
            plot_bgcolor=PLOT_BG,
            paper_bgcolor=PAPER_BG,
            height=450,
            hovermode="x unified",
            hoverlabel={
                "bgcolor": "white",
                "font_size": 13,
                "font_family": FONT_FAMILY,
                "bordercolor": "#ddd",
            },
            xaxis={
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
            },
            yaxis={
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
                "tickformat": ",.0f",
            },
        )

        # Customize line style
        fig.update_traces(
            line={"width": 3, "color": PRIMARY_COLOR},
            marker={"size": 8, "color": SECONDARY_COLOR},
        )

        return fig
    except KeyError as e:
        logger.error("Missing required column in monthly sales data: %s", str(e))
        return go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating monthly sales chart: %s", str(e))
        return go.Figure()


@callback(Output("top-products-chart", "figure"), Input("sales-data-store", "data"))
def update_top_products_chart(data):
    """
    Update the top selling products chart.

    Creates a horizontal bar chart showing the top 10 best-selling products.

    Args:
        data (dict): Cached sales data from dcc.Store

    Returns:
        go.Figure: Plotly figure object for the bar chart
    """
    if not data or not data.get("top_products"):
        logger.warning("No top products data available for chart")
        return go.Figure()

    try:
        df = pd.DataFrame(data["top_products"]).head(10)

        fig = px.bar(
            df,
            x="total_quantity",
            y="product_name",
            orientation="h",
            color="net_revenue",
            labels={
                "product_name": "محصول",
                "total_quantity": "تعداد فروش",
                "net_revenue": "درآمد",
            },
            color_continuous_scale="Blues",
        )

        # Apply styling
        fig.update_layout(
            title={
                "text": "پرفروش‌ترین محصولات",
                "x": 0.5,
                "font": {"size": 18, "family": FONT_FAMILY},
            },
            font={"family": FONT_FAMILY, "size": 13, "color": NEUTRAL_COLOR},
            margin={"t": 60, "b": 50, "l": 60, "r": 40, "pad": 10},
            plot_bgcolor=PLOT_BG,
            paper_bgcolor=PAPER_BG,
            height=450,
            hovermode="closest",
            xaxis={
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
                "tickformat": ",",
            },
            yaxis={
                "showgrid": False,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
                "categoryorder": "total ascending",
            },
        )

        return fig
    except KeyError as e:
        logger.error("Missing required column in top products data: %s", str(e))
        return go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating top products chart: %s", str(e))
        return go.Figure()


@callback(Output("top-categories-chart", "figure"), Input("sales-data-store", "data"))
def update_top_categories_chart(data):
    """
    Update the top categories chart.

    Creates a grouped bar chart showing the top 3 categories by order count each month.

    Args:
        data (dict): Cached sales data from dcc.Store

    Returns:
        go.Figure: Plotly figure object for the bar chart
    """
    if not data or not data.get("top_categories"):
        logger.warning("No top categories data available for chart")
        return go.Figure()

    try:
        df = pd.DataFrame(data["top_categories"])
        df = df.sort_values(["month", "order_count"], ascending=[True, False])
        top_categories = df.groupby("month").head(3)
        top_categories["month"] = top_categories["month"].apply(lambda x: x[:7])

        fig = px.bar(
            top_categories,
            x="month",
            y="order_count",
            color="category",
            labels={
                "month": "ماه",
                "order_count": "تعداد سفارشات",
                "category": "دسته‌بندی",
            },
            barmode="group",
        )

        # Apply styling
        fig.update_layout(
            title={
                "text": "دسته‌بندی‌های برتر هر ماه",
                "x": 0.5,
                "font": {"size": 18, "family": FONT_FAMILY},
            },
            font={"family": FONT_FAMILY, "size": 13, "color": NEUTRAL_COLOR},
            margin={"t": 60, "b": 80, "l": 60, "r": 40, "pad": 10},
            plot_bgcolor=PLOT_BG,
            paper_bgcolor=PAPER_BG,
            height=450,
            hovermode="x unified",
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "right",
                "x": 1,
            },
            xaxis={
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
            },
            yaxis={
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
                "tickformat": ",",
            },
        )

        return fig
    except KeyError as e:
        logger.error("Missing required column in categories data: %s", str(e))
        return go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating categories chart: %s", str(e))
        return go.Figure()


@callback(Output("cohort-analysis-chart", "figure"), Input("sales-data-store", "data"))
def update_cohort_analysis(data):
    """
    Update the customer cohort analysis chart.

    Creates a bar chart showing customer cohorts based on lifetime value (CLV) ranges.

    Args:
        data (dict): Cached sales data from dcc.Store

    Returns:
        go.Figure: Plotly figure object for the cohort analysis chart
    """
    if not data or not data.get("clv_data"):
        logger.warning("No CLV data available for cohort analysis")
        return go.Figure()

    try:
        df = pd.DataFrame(data["clv_data"])

        # Create cohorts based on customer lifetime value ranges
        bins = [0, 1000000, 5000000, 10000000, float("inf")]
        labels = ["1. <1M", "2. 1-5M", "3. 5-10M", "4. >10M"]
        df["cohort"] = pd.cut(df["lifetime_value"], bins=bins, labels=labels)

        cohort_data = (
            df.groupby("cohort")
            .agg(
                avg_orders=("total_orders", "mean"),
                avg_clv=("lifetime_value", "mean"),
                customer_count=("lifetime_value", "count"),
            )
            .reset_index()
        )

        fig = px.bar(
            cohort_data,
            x="cohort",
            y="avg_clv",
            labels={
                "cohort": "گروه مشتریان",
                "avg_clv": "میانگین ارزش طول عمر",
                "customer_count": "تعداد مشتریان",
            },
            text="avg_orders",
            color="customer_count",
            color_continuous_scale="Viridis",
        )

        # Apply styling
        fig.update_layout(
            title={
                "text": "تحلیل گروه‌های مشتریان بر اساس ارزش طول عمر",
                "x": 0.5,
                "font": {"size": 18, "family": FONT_FAMILY},
            },
            font={"family": FONT_FAMILY, "size": 13, "color": NEUTRAL_COLOR},
            margin={"t": 60, "b": 50, "l": 60, "r": 40, "pad": 10},
            plot_bgcolor=PLOT_BG,
            paper_bgcolor=PAPER_BG,
            height=450,
            hovermode="closest",
            xaxis={
                "showgrid": False,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
                "title": "گروه مشتریان",
            },
            yaxis={
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
                "title": "میانگین ارزش طول عمر (تومان)",
                "tickformat": ",.0f",
            },
            coloraxis_colorbar={"title": "تعداد مشتریان", "thickness": 10, "len": 0.5},
        )

        fig.update_traces(
            texttemplate="%{text:.1f} سفارش",
            textposition="outside",
            hovertemplate=(
                "<b>گروه: %{x}</b><br>"
                + "میانگین ارزش: %{y:,.0f} تومان<br>"
                + "میانگین سفارشات: %{text:.1f}<br>"
                + "تعداد مشتریان: %{marker.color}"
            ),
        )

        return fig
    except KeyError as e:
        logger.error("Missing required column in CLV data: %s", str(e))
        return go.Figure()
    except ValueError as e:
        logger.error("Data processing error in cohort analysis: %s", str(e))
        return go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating cohort analysis chart: %s", str(e))
        return go.Figure()


@callback(Output("clv-distribution-chart", "figure"), Input("sales-data-store", "data"))
def update_clv_chart(data):
    """
    Update the CLV distribution chart.

    Creates a box plot showing the distribution of customer lifetime values.

    Args:
        data (dict): Cached sales data from dcc.Store

    Returns:
        go.Figure: Plotly figure object for the box plot
    """
    if not data or not data.get("clv_data"):
        logger.warning("No CLV data available for distribution chart")
        return go.Figure()

    try:
        df = pd.DataFrame(data["clv_data"])

        fig = px.box(
            df,
            y="lifetime_value",
            labels={"lifetime_value": "ارزش طول عمر مشتری"},
            points=False,
        )

        # Apply styling
        fig.update_layout(
            title={
                "text": "توزیع ارزش طول عمر مشتریان",
                "x": 0.5,
                "font": {"size": 18, "family": FONT_FAMILY},
            },
            font={"family": FONT_FAMILY, "size": 13, "color": NEUTRAL_COLOR},
            margin={"t": 60, "b": 50, "l": 60, "r": 40, "pad": 10},
            plot_bgcolor=PLOT_BG,
            paper_bgcolor=PAPER_BG,
            height=450,
            hovermode="y",
            xaxis={"showgrid": False, "showticklabels": False},
            yaxis={
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
                "tickformat": ",.0f",
            },
        )

        # Customize box plot colors
        fig.update_traces(marker_color=PRIMARY_COLOR, line_color=SECONDARY_COLOR)

        return fig
    except KeyError as e:
        logger.error("Missing required column in CLV data: %s", str(e))
        return go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating CLV distribution chart: %s", str(e))
        return go.Figure()


@callback(
    Output("product-attributes-chart", "figure"), Input("sales-year-filter", "value")
)
def update_product_attributes_chart(_year):
    """
    Update the product attributes popularity chart.

    Creates a pie chart showing the distribution of popular product attributes.

    Args:
        year (int): The selected year (unused in this chart)

    Returns:
        go.Figure: Plotly figure object for the pie chart
    """
    if not DB_ENGINE:
        logger.error("Database engine not available for product attributes chart")
        return go.Figure()

    try:
        df = get_product_attributes_popularity(DB_ENGINE)

        if df.empty:
            logger.warning("No data returned for product attributes popularity")
            return go.Figure()

        fig = px.pie(
            df,
            names="attribute",
            values="product_count",
            hole=0.4,
            labels={"attribute": "ویژگی محصول", "product_count": "تعداد"},
        )

        # Apply styling
        fig.update_layout(
            title={
                "text": "ویژگی‌های پرکاربرد محصولات",
                "x": 0.5,
                "font": {"size": 18, "family": FONT_FAMILY},
            },
            font={"family": FONT_FAMILY, "size": 13, "color": NEUTRAL_COLOR},
            margin={"t": 60, "b": 50, "l": 60, "r": 40, "pad": 10},
            plot_bgcolor=PLOT_BG,
            paper_bgcolor=PAPER_BG,
            height=450,
            hovermode="closest",
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": -0.2,
                "xanchor": "center",
                "x": 0.5,
            },
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            marker={"line": {"color": "#fff", "width": 1}},
        )

        return fig
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating product attributes chart: %s", str(e))
        return go.Figure()


@callback(
    Output("recent-purchases-table", "data"), Input("recent-purchases-limit", "value")
)
def update_recent_purchases_table(limit):
    """
    Update the recent purchases data table.

    Fetches and displays the most recent purchases with a configurable limit.

    Args:
        limit (int): Number of records to display

    Returns:
        list: List of dictionaries representing table rows
    """
    if not DB_ENGINE:
        logger.error("Database engine not available for recent purchases table")
        return []

    try:
        if not limit or limit < 1:
            limit = 10
            logger.info("Using default limit value: %s", limit)

        df = get_recent_purchases(DB_ENGINE, limit)
        return df.to_dict("records")
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error fetching recent purchases: %s", str(e))
        return []


@callback(
    Output("download-recent-purchases", "data"),
    Input("btn-export-recent-purchases", "n_clicks"),
    Input("recent-purchases-limit", "value"),
    prevent_initial_call=True,
)
def export_recent_purchases(_n_clicks, limit):
    """
    Export recent purchases data to Excel format.

    Triggered when the export button is clicked. Generates an Excel file
    containing the most recent purchases with the specified limit.

    Args:
        n_clicks (int): Number of times export button has been clicked
        limit (int): Number of records to export

    Returns:
        dcc.send_bytes: Excel file download
    """
    if not DB_ENGINE:
        logger.error("Database engine not available in export_recent_purchases")
        return no_update

    ctx = dash.callback_context
    if (
        not ctx.triggered
        or "btn-export-recent-purchases" not in ctx.triggered[0]["prop_id"]
    ):
        return no_update

    try:
        if not limit or limit < 1:
            limit = 10
            logger.info("Using default limit value: %s", limit)

        df = get_recent_purchases(DB_ENGINE, limit)
        logger.info("Exporting %s recent purchases", len(df))

        # Convert to Excel in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            df.to_excel(writer, index=False, sheet_name="Recent Purchases")
            worksheet = writer.sheets["Recent Purchases"]
            worksheet.right_to_left()

        output.seek(0)
        return dcc.send_bytes(
            output.getvalue(),
            f"recent_purchases_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.xlsx",
        )
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error exporting recent purchases: %s", str(e))
        return no_update
