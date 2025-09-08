"""Marketing Analytics Dashboard Module

This module provides a comprehensive marketing analytics dashboard for an e-commerce platform.
It includes visualizations for coupon redemption trends, loyalty program engagement,
top coupons, and top loyalty users.
"""

# Standard library imports
import logging

# Third-party imports
from dash import dcc, html, Input, Output, callback, dash_table
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Local application imports
from db.connection import get_engine
from db.queries import (
    get_available_years,
    get_coupon_redemption_trend,
    get_top_coupons,
    get_loyalty_engagement_trend,
    get_top_loyalty_users,
)
from components.metrics import metric_card, loading_card
from core.common_styling_constants import (
    FONT_FAMILY,
    PRIMARY_COLOR,
    SECONDARY_COLOR,
    NEUTRAL_COLOR,
    GRID_COLOR,
    PLOT_BG,
    PAPER_BG,
)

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

# Get available years
try:
    if DB_ENGINE:
        years_data = get_available_years(DB_ENGINE)
        years = years_data["year"].astype(int).tolist() if not years_data.empty else []
        logger.info("Retrieved available years: %s", years)
    else:
        years = []
        logger.warning("Database engine not available for fetching years")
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
                                id="marketing-year-filter",
                                options=[
                                    {"label": str(y), "value": y}
                                    for y in sorted(years, reverse=True)
                                ],
                                placeholder="انتخاب سال",
                                value=years[-1] if years else None,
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
        # Marketing Metrics
        dbc.Row(
            [
                dbc.Col(
                    loading_card("coupon-orders-card", "سفارشات با کوپن"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("total-discount-card", "مجموع تخفیف‌ها"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("points-earned-card", "امتیازات کسب شده"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("points-redeemed-card", "امتیازات استفاده شده"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
            ],
            className="mb-4 g-2",
        ),
        # Coupon Redemption Trends
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="coupon-trend-chart", config={"displayModeBar": False}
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
        # Top Coupons and Loyalty Trends
        dbc.Row(
            [
                # Top Coupons Table
                dbc.Col(
                    html.Div(
                        [
                            html.H4("کوپن‌های برتر", className="text-center mb-3"),
                            dash_table.DataTable(
                                id="top-coupons-table",
                                style_table={
                                    "overflowX": "auto",
                                    "borderRadius": "8px",
                                    "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                                },
                                style_header={
                                    "backgroundColor": PRIMARY_COLOR,
                                    "color": "white",
                                    "fontWeight": "bold",
                                    "textAlign": "center",
                                },
                                style_cell={
                                    "textAlign": "center",
                                    "fontFamily": FONT_FAMILY,
                                    "padding": "10px",
                                },
                                page_size=10,
                                sort_action="native",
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
                    lg=6,
                    md=12,
                    sm=12,
                    className="mb-4",
                ),
                # Loyalty Points Trend Chart
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="loyalty-trend-chart", config={"displayModeBar": False}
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
            ]
        ),
        # Top Loyalty Users Table
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.H4(
                                "کاربران برتر وفاداری", className="text-center mb-3"
                            ),
                            dash_table.DataTable(
                                id="top-loyalty-users-table",
                                style_table={
                                    "overflowX": "auto",
                                    "borderRadius": "8px",
                                    "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                                },
                                style_header={
                                    "backgroundColor": PRIMARY_COLOR,
                                    "color": "white",
                                    "fontWeight": "bold",
                                    "textAlign": "center",
                                },
                                style_cell={
                                    "textAlign": "center",
                                    "fontFamily": FONT_FAMILY,
                                    "padding": "10px",
                                },
                                page_size=10,
                                sort_action="native",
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
                    lg=6,
                    md=12,
                    sm=12,
                    className="mb-4",
                ),
            ]
        ),
        # Hidden div to store intermediate data
        dcc.Store(id="marketing-data-store"),
    ],
    style={"overflowX": "hidden", "padding": "15px"},
)


@callback(
    Output("marketing-data-store", "data"),
    Input("marketing-year-filter", "value"),
)
def update_marketing_data(selected_year):
    """Cache all marketing data needed for the dashboard page.

    Fetches various marketing metrics from the database based on the selected year
    and stores them in a dcc.Store component for use in other callbacks.

    Args:
        selected_year (int): The year selected in the filter dropdown

    Returns:
        dict: Dictionary containing cached data for:
            - coupon_trend
            - top_coupons
            - loyalty_trend
            - top_loyalty_users
    """
    if not DB_ENGINE:
        logger.error("Database engine not available in update_marketing_data")
        return {}

    if not selected_year:
        logger.warning("No year selected in update_marketing_data")
        return {}

    try:
        data = {
            "coupon_trend": get_coupon_redemption_trend(
                DB_ENGINE, selected_year
            ).to_dict("records"),
            "top_coupons": get_top_coupons(DB_ENGINE, selected_year, limit=10).to_dict(
                "records"
            ),
            "loyalty_trend": get_loyalty_engagement_trend(
                DB_ENGINE, selected_year
            ).to_dict("records"),
            "top_loyalty_users": get_top_loyalty_users(
                DB_ENGINE, selected_year, limit=10
            ).to_dict("records"),
            "selected_year": selected_year,
        }
        logger.info("Successfully cached marketing data for year %s", selected_year)
        return data
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error in update_marketing_data: %s", str(e))
        return {}


@callback(
    Output("coupon-orders-card", "children"),
    Output("total-discount-card", "children"),
    Output("points-earned-card", "children"),
    Output("points-redeemed-card", "children"),
    Input("marketing-data-store", "data"),
)
def update_metrics(data):
    """Update the key marketing metrics cards.

    Calculates and displays:
        1. Coupon orders
        2. Total discounts
        3. Loyalty points earned
        4. Loyalty points redeemed

    Args:
        data (dict): Cached marketing data from dcc.Store

    Returns:
        tuple: Four dbc.Col components containing metric cards
    """
    if not data:
        logger.warning("No data available in update_metrics")
        return [loading_card()] * 4  # Return loading state

    try:
        coupon_trend = pd.DataFrame(data["coupon_trend"])
        loyalty_trend = pd.DataFrame(data["loyalty_trend"])

        # Calculate metrics
        coupon_orders = coupon_trend.get("coupon_orders", pd.Series([0])).sum()
        total_discount = coupon_trend.get("total_discount", pd.Series([0])).sum()
        points_earned = loyalty_trend.get("points_earned", pd.Series([0])).sum()
        points_redeemed = loyalty_trend.get("points_redeemed", pd.Series([0])).sum()

        return [
            metric_card("سفارشات با کوپن", f"{coupon_orders:,}", "#28a745"),
            metric_card("مجموع تخفیف‌ها", f"{total_discount:,.0f} تومان", "#17a2b8"),
            metric_card("امتیازات کسب شده", f"{points_earned:,}", "#ffc107"),
            metric_card("امتیازات استفاده شده", f"{points_redeemed:,}", "#dc3545"),
        ]
    except KeyError as e:
        logger.error("Missing key in data dictionary: %s", str(e))
        return [metric_card("خطا", "داده ناقص", "#dc3545")] * 4
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error in update_metrics: %s", str(e))
        return [metric_card("خطا", "خطای سیستمی", "#dc3545")] * 4


@callback(
    Output("coupon-trend-chart", "figure"),
    Input("marketing-data-store", "data"),
)
def update_coupon_trend_chart(data):
    """Update the coupon redemption trend chart.

    Creates a dual-axis chart showing coupon orders and total discounts over time.

    Args:
        data (dict): Cached marketing data from dcc.Store

    Returns:
        go.Figure: Plotly figure object for the chart
    """
    if not data or not data.get("coupon_trend"):
        logger.warning("No coupon trend data available for chart")
        return go.Figure()

    try:
        df = pd.DataFrame(data["coupon_trend"])
        fig = px.bar(
            df,
            x="month",
            y="coupon_orders",
            labels={
                "coupon_orders": "تعداد سفارشات با کوپن",
                "month": "ماه",
            },
            color_discrete_sequence=[PRIMARY_COLOR],
        )

        # Add discount line
        fig.add_trace(
            go.Scatter(
                x=df["month"],
                y=df["total_discount"],
                name="تخفیف کل",
                yaxis="y2",
                mode="lines+markers",
                line={"color": SECONDARY_COLOR, "width": 3},
            )
        )

        # Apply consistent styling
        fig.update_layout(
            title={
                "text": "روند استفاده از کوپن‌ها در طول زمان",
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
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "center",
                "x": 0.5,
            },
            yaxis={
                "title": "تعداد سفارشات",
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
            },
            yaxis2={
                "title": "تخفیف (تومان)",
                "overlaying": "y",
                "side": "right",
                "showgrid": False,
                "title_font": {"size": 14},
                "tickformat": ",.0f",
            },
            xaxis={
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
            },
        )

        return fig
    except KeyError as e:
        logger.error("Missing required column in coupon trend data: %s", str(e))
        return go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating coupon trend chart: %s", str(e))
        return go.Figure()


@callback(
    Output("loyalty-trend-chart", "figure"),
    Input("marketing-data-store", "data"),
)
def update_loyalty_trend_chart(data):
    """Update the loyalty program engagement chart.

    Creates a grouped bar chart showing points earned vs. points redeemed over time.

    Args:
        data (dict): Cached marketing data from dcc.Store

    Returns:
        go.Figure: Plotly figure object for the chart
    """
    if not data or not data.get("loyalty_trend"):
        logger.warning("No loyalty trend data available for chart")
        return go.Figure()

    try:
        df = pd.DataFrame(data["loyalty_trend"])
        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=df["month"],
                y=df["points_earned"],
                name="امتیازات کسب شده",
                marker_color=PRIMARY_COLOR,
            )
        )

        fig.add_trace(
            go.Bar(
                x=df["month"],
                y=df["points_redeemed"],
                name="امتیازات استفاده شده",
                marker_color=SECONDARY_COLOR,
            )
        )

        # Apply consistent styling
        fig.update_layout(
            title={
                "text": "روند امتیازات وفاداری در طول زمان",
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
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "center",
                "x": 0.5,
            },
            barmode="group",
            xaxis={
                "title": "ماه",
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
            },
            yaxis={
                "title": "تعداد امتیاز",
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
                "tickformat": ",.0f",
            },
        )

        return fig
    except KeyError as e:
        logger.error("Missing required column in loyalty trend data: %s", str(e))
        return go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating loyalty trend chart: %s", str(e))
        return go.Figure()


@callback(
    Output("top-coupons-table", "data"),
    Output("top-coupons-table", "columns"),
    Input("marketing-data-store", "data"),
)
def update_top_coupons_table(data):
    """Update the top coupons data table.

    Formats and displays the most effective coupons in a sortable table.

    Args:
        data (dict): Cached marketing data from dcc.Store

    Returns:
        tuple: (data records, column definitions) for the DataTable
    """
    if not data or not data.get("top_coupons"):
        logger.warning("No top coupons data available for table")
        return [], []

    try:
        df = pd.DataFrame(data["top_coupons"])

        # Format numeric columns
        if "total_discount" in df.columns:
            df["total_discount"] = df["total_discount"].apply(lambda x: f"{x:,.0f}")

        # Create columns for DataTable
        columns = [
            {"name": "کد کوپن", "id": "coupon_code"},
            {"name": "تعداد استفاده", "id": "usage_count"},
            {"name": "مجموع تخفیف (تومان)", "id": "total_discount"},
        ]

        return df.to_dict("records"), columns
    except KeyError as e:
        logger.error("Missing required column in top coupons data: %s", str(e))
        return [], []
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error processing top coupons table: %s", str(e))
        return [], []


@callback(
    Output("top-loyalty-users-table", "data"),
    Output("top-loyalty-users-table", "columns"),
    Input("marketing-data-store", "data"),
)
def update_top_loyalty_users_table(data):
    """Update the top loyalty users data table.

    Formats and displays the most engaged loyalty program users in a sortable table.

    Args:
        data (dict): Cached marketing data from dcc.Store

    Returns:
        tuple: (data records, column definitions) for the DataTable
    """
    if not data or not data.get("top_loyalty_users"):
        logger.warning("No top loyalty users data available for table")
        return [], []

    try:
        df = pd.DataFrame(data["top_loyalty_users"])

        # Format numeric columns if needed
        if "points_earned" in df.columns:
            df["points_earned"] = df["points_earned"].apply(lambda x: f"{x:,.0f}")

        # Create columns for DataTable
        columns = [
            {"name": "نام کاربر", "id": "user_name"},
            {"name": "امتیازات کسب شده", "id": "points_earned"},
        ]

        return df.to_dict("records"), columns
    except KeyError as e:
        logger.error("Missing required column in top loyalty users data: %s", str(e))
        return [], []
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error processing top loyalty users table: %s", str(e))
        return [], []
