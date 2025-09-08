"""Customer Analytics Dashboard Module

This module provides a comprehensive customer analytics dashboard for an e-commerce platform.
It includes visualizations for engagement metrics, high-value customers, and behavioral segmentation.
"""

# Standard library imports
import logging

# Third-party imports
from dash import dcc, html, Input, Output, State, callback, dash_table
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Local application imports
from db.connection import get_engine
from db.queries import (
    get_form_submissions_trend,
    get_high_value_customers,
    get_available_years,
    get_customer_segment_counts,
    get_customer_segments,
)
from components.metrics import metric_card, loading_card
from core.common_styling_constants import (
    FONT_FAMILY,
    PRIMARY_COLOR,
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
        dcc.Download(id="download-hv-customers"),
        dcc.Download(id="download-behavior-segment"),
        dcc.Download(id="download-product-segment"),
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.Label("سال", style={"marginRight": "10px"}),
                            dcc.Dropdown(
                                id="customer-year-filter",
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
        # User Engagement Metrics
        dbc.Row(
            [
                dbc.Col(
                    loading_card("total-forms-card", "کل فرم‌های ارسالی"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("avg-forms-card", "میانگین ماهانه فرم‌ها"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("top-month-card", "پربارترین ماه"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("hv-customers-card", "مشتریان ارزشمند"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
            ],
            className="mb-4 g-2",
        ),
        # Form Submission Trends
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="form-submissions-chart",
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
                    className="mb-4",
                ),
            ]
        ),
        # High-Value Customers
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.H4(
                                "پروفایل مشتریان ارزشمند", className="text-center mb-3"
                            ),
                            dash_table.DataTable(
                                id="hv-customers-table",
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
                                style_data_conditional=[
                                    {
                                        "if": {"column_id": "customer_name"},
                                        "textAlign": "right",
                                    },
                                    {"if": {"column_id": "city"}, "textAlign": "right"},
                                ],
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
                    className="mb-4",
                ),
                dbc.Button(
                    "خروجی Excel",
                    id="hv-export-button",
                    color="success",
                    className="mb-2",
                ),
            ]
        ),
        # Customer Segmentation
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.Div(
                                dcc.Graph(
                                    id="behavior-segments-chart",
                                    config={"displayModeBar": False},
                                ),
                                className="chart-container",
                                style={
                                    "borderRadius": "8px",
                                    "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                                    "padding": "15px",
                                },
                            ),
                            html.Div(
                                [
                                    html.H5(
                                        "لیست مشتریان در بخش رفتار خرید",
                                        className="text-center mt-4 mb-2",
                                    ),
                                    dbc.Row(
                                        [
                                            dbc.Col(
                                                dcc.Dropdown(
                                                    id="behavior-segment-dropdown",
                                                    placeholder="انتخاب بخش رفتار خرید",
                                                    clearable=False,
                                                    style={"direction": "rtl"},
                                                ),
                                                width=6,
                                            ),
                                            dbc.Col(
                                                html.Div(
                                                    id="behavior-segment-count",
                                                    className="text-center text-muted",
                                                    style={"paddingTop": "8px"},
                                                ),
                                                width=6,
                                            ),
                                            dbc.Col(
                                                dbc.Button(
                                                    "خروجی Excel",
                                                    id="behavior-export-button",
                                                    color="success",
                                                    className="mb-2",
                                                ),
                                                width=2,
                                            ),
                                        ],
                                        className="mb-3",
                                    ),
                                    dash_table.DataTable(
                                        id="behavior-segment-table",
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
                                        style_data_conditional=[
                                            {
                                                "if": {"column_id": "customer_name"},
                                                "textAlign": "right",
                                            },
                                            {
                                                "if": {"column_id": "city"},
                                                "textAlign": "right",
                                            },
                                        ],
                                        page_size=10,
                                        sort_action="native",
                                    ),
                                ],
                                className="mt-4",
                            ),
                        ]
                    ),
                    width=12,
                    lg=6,
                    md=12,
                    sm=12,
                    className="mb-4",
                ),
                dbc.Col(
                    html.Div(
                        [
                            html.Div(
                                dcc.Graph(
                                    id="product-segments-chart",
                                    config={"displayModeBar": False},
                                ),
                                className="chart-container",
                                style={
                                    "borderRadius": "8px",
                                    "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
                                    "padding": "15px",
                                },
                            ),
                            html.Div(
                                [
                                    html.H5(
                                        "لیست مشتریان در بخش نوع محصول",
                                        className="text-center mt-4 mb-2",
                                    ),
                                    dbc.Row(
                                        [
                                            dbc.Col(
                                                dcc.Dropdown(
                                                    id="product-segment-dropdown",
                                                    placeholder="انتخاب بخش نوع محصول",
                                                    clearable=False,
                                                    style={"direction": "rtl"},
                                                ),
                                                width=6,
                                            ),
                                            dbc.Col(
                                                html.Div(
                                                    id="product-segment-count",
                                                    className="text-center text-muted",
                                                    style={"paddingTop": "8px"},
                                                ),
                                                width=6,
                                            ),
                                            dbc.Col(
                                                dbc.Button(
                                                    "خروجی Excel",
                                                    id="product-export-button",
                                                    color="success",
                                                    className="mb-2",
                                                ),
                                                width=2,
                                            ),
                                        ],
                                        className="mb-3",
                                    ),
                                    dash_table.DataTable(
                                        id="product-segment-table",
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
                                        style_data_conditional=[
                                            {
                                                "if": {"column_id": "customer_name"},
                                                "textAlign": "right",
                                            },
                                            {
                                                "if": {"column_id": "city"},
                                                "textAlign": "right",
                                            },
                                        ],
                                        page_size=10,
                                        sort_action="native",
                                    ),
                                ],
                                className="mt-4",
                            ),
                        ]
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
        # Hidden div to store intermediate data
        dcc.Store(id="customer-data-store"),
    ],
    style={"overflowX": "hidden", "padding": "15px"},
)


@callback(Output("customer-data-store", "data"), Input("customer-year-filter", "value"))
def update_customer_data(selected_year):
    """Cache all data needed for the customer dashboard page

    Fetches customer engagement metrics, high-value customers, and segmentation data
    from the database and stores them in a dcc.Store component.

    Args:
        selected_year (int): The selected year for filtering data

    Returns:
        dict: Dictionary containing cached customer data
    """
    if not DB_ENGINE:
        logger.error("Database engine not available in update_customer_data")
        return {}

    if not selected_year:
        logger.warning("No year selected in update_customer_data")
        return {}

    try:
        # Get form submissions for all years (year filter applied in callback)
        form_data = get_form_submissions_trend(DB_ENGINE)

        # Get high-value customers (threshold = 10,000,000, recent months = 6)
        hv_customers = get_high_value_customers(DB_ENGINE, 10000000, 6, limit=10000)

        # Get customer segments
        segment_counts = get_customer_segment_counts(DB_ENGINE)
        customer_segments = get_customer_segments(DB_ENGINE)

        # Convert datetime objects to string representations
        if not hv_customers.empty:
            hv_customers = hv_customers.copy()
            if "last_purchase_date" in hv_customers.columns:
                hv_customers["last_purchase_date"] = hv_customers[
                    "last_purchase_date"
                ].apply(lambda x: x.strftime("%Y-%m-%d") if not pd.isnull(x) else "")

        data = {
            "form_submissions": form_data.to_dict("records"),
            "hv_customers": hv_customers.to_dict("records"),
            "segment_counts": segment_counts.to_dict("records"),
            "customer_segments": customer_segments.to_dict("records"),
            "selected_year": selected_year,
        }
        logger.info("Successfully cached customer data for year %s", selected_year)
        return data
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error in update_customer_data: %s", str(e))
        return {}


@callback(
    Output("total-forms-card", "children"),
    Output("avg-forms-card", "children"),
    Output("top-month-card", "children"),
    Output("hv-customers-card", "children"),
    Input("customer-data-store", "data"),
)
def update_metrics(data):
    """Update the engagement metrics cards with customer data

    Calculates and displays:
        1. Total form submissions
        2. Average monthly form submissions
        3. Month with highest submissions
        4. Count of high-value customers

    Args:
        data (dict): Cached customer data from dcc.Store

    Returns:
        tuple: Four metric card components
    """
    if not data:
        logger.warning("No data available in update_metrics")
        return [loading_card()] * 4

    try:
        # Filter form submissions by selected year
        form_df = pd.DataFrame(data["form_submissions"])
        form_df["year"] = form_df["month"].str[:4]
        form_df = form_df[form_df["year"] == str(data["selected_year"])]

        # Calculate metrics
        total_forms = form_df["submissions"].sum() if not form_df.empty else 0
        avg_forms = round(total_forms / 12) if total_forms > 0 else 0

        if not form_df.empty:
            top_month_row = form_df.loc[form_df["submissions"].idxmax()]
            top_month = top_month_row["month"][5:7]  # Extract month part (MM)
            top_month_name = f"ماه {top_month}"
        else:
            top_month_name = "ندارد"

        # Count high-value customers
        hv_count = len(data.get("hv_customers", []))

        return [
            metric_card("کل فرم‌های ارسالی", f"{total_forms:,}", "#28a745"),
            metric_card("میانگین ماهانه فرم‌ها", f"{avg_forms:,}", "#17a2b8"),
            metric_card("پربارترین ماه", top_month_name, "#ffc107"),
            metric_card("مشتریان ارزشمند", f"{hv_count} نفر", "#dc3545"),
        ]
    except KeyError as e:
        logger.error("Missing key in data dictionary: %s", str(e))
        return [metric_card("خطا", "داده ناقص", "#dc3545")] * 4
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error in update_metrics: %s", str(e))
        return [metric_card("خطا", "خطای سیستمی", "#dc3545")] * 4


@callback(
    Output("form-submissions-chart", "figure"), Input("customer-data-store", "data")
)
def update_form_submissions_chart(data):
    """Update the form submissions trend chart

    Creates a bar chart showing form submission trends over time

    Args:
        data (dict): Cached customer data from dcc.Store

    Returns:
        go.Figure: Plotly figure object for the bar chart
    """
    if not data or not data.get("form_submissions"):
        logger.warning("No form submissions data available for chart")
        return go.Figure()

    try:
        form_df = pd.DataFrame(data["form_submissions"])

        # Filter by selected year
        form_df = form_df[form_df["month"].str.startswith(str(data["selected_year"]))]

        fig = px.bar(
            form_df,
            x="month",
            y="submissions",
            labels={"submissions": "تعداد فرم‌ها", "month": "ماه"},
            color_discrete_sequence=[PRIMARY_COLOR],
        )

        # Apply styling
        fig.update_layout(
            title={
                "text": "روند ارسال فرم‌ها در طول زمان",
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

        return fig
    except KeyError as e:
        logger.error("Missing required column in form submissions data: %s", str(e))
        return go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating form submissions chart: %s", str(e))
        return go.Figure()


@callback(
    Output("hv-customers-table", "data"),
    Output("hv-customers-table", "columns"),
    Input("customer-data-store", "data"),
)
def update_hv_customers_table(data):
    """Update the high-value customers table

    Formats and displays high-value customer data in a table

    Args:
        data (dict): Cached customer data from dcc.Store

    Returns:
        tuple: (table data, table columns)
    """
    if not data or not data.get("hv_customers"):
        logger.warning("No high-value customers data available")
        return [], []

    try:
        df = pd.DataFrame(data["hv_customers"])

        # Format numeric columns
        if "lifetime_value" in df.columns:
            df["lifetime_value"] = df["lifetime_value"].apply(lambda x: f"{x:,.0f}")
        if "recent_spend" in df.columns:
            df["recent_spend"] = df["recent_spend"].apply(lambda x: f"{x:,.0f}")

        # Create columns for DataTable
        columns = [
            {"name": "نام مشتری", "id": "customer_name"},
            {"name": "ایمیل", "id": "email"},
            {"name": "تلفن", "id": "phone"},
            {"name": "شهر", "id": "city"},
            {"name": "تعداد سفارشات", "id": "total_orders"},
            {"name": "ارزش طول عمر (تومان)", "id": "lifetime_value"},
            {"name": "خرید اخیر (تومان)", "id": "recent_spend"},
            {"name": "آخرین خرید", "id": "last_purchase_date"},
            {"name": "محصولات اخیر", "id": "recent_products"},
        ]

        return df.to_dict("records"), columns
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error updating high-value customers table: %s", str(e))
        return [], []


# Callbacks for segmentation charts


@callback(
    Output("behavior-segments-chart", "figure"),
    Output("product-segments-chart", "figure"),
    Input("customer-data-store", "data"),
)
def update_segment_charts(data):
    """Update the customer segmentation charts

    Creates pie charts for behavior and product segmentation

    Args:
        data (dict): Cached customer data from dcc.Store

    Returns:
        tuple: (behavior chart figure, product chart figure)
    """
    if not data or not data.get("segment_counts"):
        logger.warning("No segmentation data available for charts")
        return go.Figure(), go.Figure()

    try:
        segment_counts = pd.DataFrame(data["segment_counts"])

        # Prepare data for behavior segments
        behavior_df = segment_counts[segment_counts["segment_type"] == "Behavior"]
        behavior_fig = px.pie(
            behavior_df,
            names="segment_name",
            values="customer_count",
            hole=0.4,
            labels={"segment_name": "نوع رفتار", "customer_count": "تعداد مشتریان"},
            title="بخش‌بندی مشتریان بر اساس رفتار خرید",
        )

        # Prepare data for product segments
        product_df = segment_counts[segment_counts["segment_type"] == "Product"]
        product_fig = px.pie(
            product_df,
            names="segment_name",
            values="customer_count",
            hole=0.4,
            labels={"segment_name": "نوع محصول", "customer_count": "تعداد مشتریان"},
            title="بخش‌بندی مشتریان بر اساس نوع محصول",
        )

        # Apply consistent styling
        for fig in [behavior_fig, product_fig]:
            fig.update_layout(
                font={"family": FONT_FAMILY, "size": 13, "color": NEUTRAL_COLOR},
                margin={"t": 60, "b": 50, "l": 60, "r": 40, "pad": 10},
                plot_bgcolor=PLOT_BG,
                paper_bgcolor=PAPER_BG,
                height=400,
                legend={
                    "orientation": "h",
                    "yanchor": "bottom",
                    "y": -0.2,
                    "xanchor": "center",
                    "x": 0.5,
                    "font": {"family": FONT_FAMILY},
                },
                title_x=0.5,
                title_font={"size": 16, "family": FONT_FAMILY},
            )
            fig.update_traces(
                textposition="inside",
                textinfo="percent+label",
                textfont={"family": FONT_FAMILY},
                marker={"line": {"color": "#fff", "width": 1}},
            )

        return behavior_fig, product_fig
    except KeyError as e:
        logger.error("Missing required column in segmentation data: %s", str(e))
        return go.Figure(), go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating segmentation charts: %s", str(e))
        return go.Figure(), go.Figure()


# Callbacks for segmentation tables


@callback(
    Output("behavior-segment-dropdown", "options"),
    Output("behavior-segment-dropdown", "value"),
    Output("product-segment-dropdown", "options"),
    Output("product-segment-dropdown", "value"),
    Input("customer-data-store", "data"),
)
def update_segment_dropdowns(data):
    """Update the segmentation dropdown menus

    Populates dropdowns with available behavior and product segments

    Args:
        data (dict): Cached customer data from dcc.Store

    Returns:
        tuple: (behavior options, behavior value, product options, product value)
    """
    if not data or not data.get("segment_counts"):
        logger.warning("No segmentation data available for dropdowns")
        return [], None, [], None

    try:
        segment_counts = pd.DataFrame(data["segment_counts"])

        # Get behavior segments
        behavior_segments = segment_counts[segment_counts["segment_type"] == "Behavior"]
        behavior_options = [
            {
                "label": f"{row['segment_name']} ({row['customer_count']})",
                "value": row["segment_name"],
            }
            for _, row in behavior_segments.iterrows()
        ]

        behavior_value = behavior_options[0]["value"] if behavior_options else None

        # Get product segments
        product_segments = segment_counts[segment_counts["segment_type"] == "Product"]
        product_options = [
            {
                "label": f"{row['segment_name']} ({row['customer_count']})",
                "value": row["segment_name"],
            }
            for _, row in product_segments.iterrows()
        ]
        product_value = product_options[0]["value"] if product_options else None

        return behavior_options, behavior_value, product_options, product_value
    except KeyError as e:
        logger.error("Missing required column in segmentation data: %s", str(e))
        return [], None, [], None
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error updating segmentation dropdowns: %s", str(e))
        return [], None, [], None


@callback(
    Output("behavior-segment-table", "data"),
    Output("behavior-segment-table", "columns"),
    Output("behavior-segment-count", "children"),
    Input("behavior-segment-dropdown", "value"),
    Input("customer-data-store", "data"),
)
def update_behavior_segment_table(selected_segment, data):
    """Update the behavior segmentation table

    Displays customers in the selected behavior segment

    Args:
        selected_segment (str): Selected behavior segment
        data (dict): Cached customer data from dcc.Store

    Returns:
        tuple: (table data, table columns, count text)
    """
    if not data or not selected_segment or not data.get("customer_segments"):
        logger.warning("No behavior segmentation data available")
        return [], [], ""

    try:
        segments_df = pd.DataFrame(data["customer_segments"])
        segment_df = segments_df[segments_df["behavior_segment"] == selected_segment]

        # Format numeric columns
        if "total_spent" in segment_df.columns:
            segment_df["total_spent"] = segment_df["total_spent"].apply(
                lambda x: f"{x:,.0f}"
            )

        # Create columns for DataTable
        columns = [
            {"name": "نام مشتری", "id": "customer_name"},
            {"name": "ایمیل", "id": "email"},
            {"name": "تلفن", "id": "phone"},
            {"name": "تعداد سفارشات", "id": "order_count"},
            {"name": "مجموع هزینه (تومان)", "id": "total_spent"},
            {"name": "دسته‌بندی‌های خریداری شده", "id": "purchased_categories"},
        ]

        count_text = f"تعداد: {len(segment_df)} مشتری"

        return segment_df.to_dict("records"), columns, count_text
    except KeyError as e:
        logger.error(
            "Missing required column in behavior segmentation data: %s", str(e)
        )
        return [], [], ""
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error updating behavior segmentation table: %s", str(e))
        return [], [], ""


@callback(
    Output("product-segment-table", "data"),
    Output("product-segment-table", "columns"),
    Output("product-segment-count", "children"),
    Input("product-segment-dropdown", "value"),
    Input("customer-data-store", "data"),
)
def update_product_segment_table(selected_segment, data):
    """Update the product segmentation table

    Displays customers in the selected product segment

    Args:
        selected_segment (str): Selected product segment
        data (dict): Cached customer data from dcc.Store

    Returns:
        tuple: (table data, table columns, count text)
    """
    if not data or not selected_segment or not data.get("customer_segments"):
        logger.warning("No product segmentation data available")
        return [], [], ""

    try:
        segments_df = pd.DataFrame(data["customer_segments"])
        segment_df = segments_df[segments_df["product_segment"] == selected_segment]

        # Format numeric columns
        if "total_spent" in segment_df.columns:
            segment_df["total_spent"] = segment_df["total_spent"].apply(
                lambda x: f"{x:,.0f}"
            )

        # Create columns for DataTable
        columns = [
            {"name": "نام مشتری", "id": "customer_name"},
            {"name": "ایمیل", "id": "email"},
            {"name": "تلفن", "id": "phone"},
            {"name": "تعداد سفارشات", "id": "order_count"},
            {"name": "مجموع هزینه (تومان)", "id": "total_spent"},
            {"name": "دسته‌بندی‌های خریداری شده", "id": "purchased_categories"},
        ]

        count_text = f"تعداد: {len(segment_df)} مشتری"

        return segment_df.to_dict("records"), columns, count_text
    except KeyError as e:
        logger.error("Missing required column in product segmentation data: %s", str(e))
        return [], [], ""
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error updating product segmentation table: %s", str(e))
        return [], [], ""


# Excel Export Callbacks


@callback(
    Output("download-hv-customers", "data"),
    Input("hv-export-button", "n_clicks"),
    State("customer-data-store", "data"),
    prevent_initial_call=True,
)
def export_hv_customers(n_clicks, data):
    """Export high-value customers to Excel

    Triggered when the export button is clicked. Generates an Excel file
    containing high-value customer data.

    Args:
        n_clicks (int): Number of times export button has been clicked
        data (dict): Cached customer data from dcc.Store

    Returns:
        dcc.express.send_data_frame: Excel file download
    """
    if not n_clicks or not data or not data.get("hv_customers"):
        logger.warning("Export prevented - no data or no click")
        raise PreventUpdate

    try:
        df = pd.DataFrame(data["hv_customers"])
        return dcc.express.send_data_frame(
            df.to_excel,
            "high_value_customers.xlsx",
            sheet_name="مشتریان ارزشمند",
            index=False,
        )
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error exporting high-value customers: %s", str(e))
        raise PreventUpdate from e


@callback(
    Output("download-behavior-segment", "data"),
    Input("behavior-export-button", "n_clicks"),
    State("customer-data-store", "data"),
    State("behavior-segment-dropdown", "value"),
    prevent_initial_call=True,
)
def export_behavior_segment(n_clicks, data, selected_segment):
    """Export behavior segment to Excel

    Triggered when the export button is clicked. Generates an Excel file
    containing customer data for the selected behavior segment.

    Args:
        n_clicks (int): Number of times export button has been clicked
        data (dict): Cached customer data from dcc.Store
        selected_segment (str): Selected behavior segment

    Returns:
        dcc.express.send_data_frame: Excel file download
    """
    if (
        not n_clicks
        or not data
        or not selected_segment
        or not data.get("customer_segments")
    ):
        logger.warning("Export prevented - no data or no segment selected")
        raise PreventUpdate

    try:
        segments_df = pd.DataFrame(data["customer_segments"])
        segment_df = segments_df[segments_df["behavior_segment"] == selected_segment]
        return dcc.express.send_data_frame(
            segment_df.to_excel,
            f"behavior_segment_{selected_segment}.xlsx",
            sheet_name="بخش رفتار خرید",
            index=False,
        )
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error exporting behavior segment: %s", str(e))
        raise PreventUpdate from e


@callback(
    Output("download-product-segment", "data"),
    Input("product-export-button", "n_clicks"),
    State("customer-data-store", "data"),
    State("product-segment-dropdown", "value"),
    prevent_initial_call=True,
)
def export_product_segment(n_clicks, data, selected_segment):
    """Export product segment to Excel

    Triggered when the export button is clicked. Generates an Excel file
    containing customer data for the selected product segment.

    Args:
        n_clicks (int): Number of times export button has been clicked
        data (dict): Cached customer data from dcc.Store
        selected_segment (str): Selected product segment

    Returns:
        dcc.express.send_data_frame: Excel file download
    """
    if (
        not n_clicks
        or not data
        or not selected_segment
        or not data.get("customer_segments")
    ):
        logger.warning("Export prevented - no data or no segment selected")
        raise PreventUpdate

    try:
        segments_df = pd.DataFrame(data["customer_segments"])
        segment_df = segments_df[segments_df["product_segment"] == selected_segment]
        return dcc.express.send_data_frame(
            segment_df.to_excel,
            f"product_segment_{selected_segment}.xlsx",
            sheet_name="بخش نوع محصول",
            index=False,
        )
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error exporting product segment: %s", str(e))
        raise PreventUpdate from e
