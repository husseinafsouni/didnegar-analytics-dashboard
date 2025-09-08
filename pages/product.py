"""Product Analytics Dashboard Module

This module provides a comprehensive product analytics dashboard for an e-commerce platform.
It includes visualizations for product metrics, category performance, attribute popularity,
stock levels, and product search functionality.
"""

# Standard library imports
import io
import logging

# Third-party imports
import dash
from dash import dcc, html, Input, Output, callback, dash_table, State, no_update
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Local application imports
from db.connection import get_engine
from db.queries import (
    get_available_years,
    get_category_performance,
    get_attribute_popularity,
    get_stock_levels,
    get_top_selling_products,
    get_product_purchase_details,
    get_product_list,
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
                                id="product-year-filter",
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
        # Product Performance Metrics
        dbc.Row(
            [
                dbc.Col(
                    loading_card("total-products-card", "کل محصولات"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("in-stock-card", "موجودی در انبار"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("top-product-card", "پرفروش‌ترین محصول"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
                dbc.Col(
                    loading_card("categories-card", "دسته‌بندی‌ها"),
                    width=12,
                    lg=3,
                    md=6,
                    sm=12,
                ),
            ],
            className="mb-4 g-2",
        ),
        # Category Performance
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="category-performance-chart",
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
        # Top Products Table
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.H4("محصولات پرفروش", className="text-center mb-3"),
                            dash_table.DataTable(
                                id="top-products-table",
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
                    className="mb-4",
                ),
            ]
        ),
        # Attribute Popularity
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        dcc.Graph(
                            id="attribute-popularity-chart",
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
        # Product Search Section
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.H4(
                                "جستجوی محصول بر اساس فروش در سال",
                                className="text-center mb-3",
                            ),
                            dbc.InputGroup(
                                [
                                    dbc.Input(
                                        id="product-search-input",
                                        placeholder="نام محصول را وارد کنید...",
                                        type="text",
                                        list="product-list",
                                        style={
                                            "textAlign": "right",
                                            "fontFamily": FONT_FAMILY,
                                        },
                                    ),
                                    dbc.Button(
                                        "جستجو",
                                        id="product-search-button",
                                        color="primary",
                                        style={"borderRadius": "5px"},
                                    ),
                                ],
                                className="mb-3",
                            ),
                            dcc.Loading(
                                id="loading-product-search",
                                type="circle",
                                children=[
                                    dash_table.DataTable(
                                        id="product-purchase-details-table",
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
                                    html.Div(
                                        id="export-button-container",
                                        className="d-flex justify-content-center mt-3",
                                        children=[
                                            dbc.Button(
                                                "خروجی Excel",
                                                id="export-product-purchase-details",
                                                color="success",
                                                className="mt-3",
                                                style={"display": "none"},
                                            ),
                                            dcc.Download(
                                                id="download-product-purchase-details"
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            # Product suggestions datalist
                            html.Datalist(
                                id="product-list",
                                children=(
                                    [
                                        html.Option(value=product)
                                        for product in get_product_list(DB_ENGINE)[
                                            "name"
                                        ].tolist()
                                    ]
                                    if DB_ENGINE
                                    else []
                                ),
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
            ]
        ),
        # Hidden div to store intermediate data
        dcc.Store(id="product-data-store"),
        dcc.Store(id="product-search-data-store"),
    ],
    style={"overflowX": "hidden", "padding": "15px"},
)


@callback(Output("product-data-store", "data"), Input("product-year-filter", "value"))
def update_product_data(selected_year):
    """Cache all product data needed for the dashboard page.

    Fetches various product metrics from the database based on the selected year
    and stores them in a dcc.Store component for use in other callbacks.

    Args:
        selected_year (int): The year selected in the filter dropdown

    Returns:
        dict: Dictionary containing cached data for:
            - stock_levels
            - category_performance
            - attribute_popularity
            - top_products
    """
    if not DB_ENGINE:
        logger.error("Database engine not available in update_product_data")
        return {}

    if not selected_year:
        logger.warning("No year selected in update_product_data")
        return {}

    try:
        data = {
            "stock_levels": get_stock_levels(DB_ENGINE).to_dict("records"),
            "category_performance": get_category_performance(
                DB_ENGINE, selected_year
            ).to_dict("records"),
            "attribute_popularity": get_attribute_popularity(DB_ENGINE).to_dict(
                "records"
            ),
            "top_products": get_top_selling_products(
                DB_ENGINE, selected_year, limit=10
            ).to_dict("records"),
            "selected_year": selected_year,
        }
        logger.info("Successfully cached product data for year %s", selected_year)
        return data
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error in update_product_data: %s", str(e))
        return {}


@callback(
    Output("total-products-card", "children"),
    Output("in-stock-card", "children"),
    Output("top-product-card", "children"),
    Output("categories-card", "children"),
    Input("product-data-store", "data"),
)
def update_metrics(data):
    """Update the key metrics cards with product data.

    Calculates and displays:
        1. Total products
        2. Products in stock
        3. Top selling product
        4. Number of categories

    Args:
        data (dict): Cached product data from dcc.Store

    Returns:
        tuple: Four dbc.Col components containing metric cards
    """
    if not data:
        logger.warning("No data available in update_metrics")
        return [loading_card()] * 4  # Return loading state

    try:
        stock_levels = pd.DataFrame(data["stock_levels"])
        category_perf = pd.DataFrame(data["category_performance"])
        top_products = pd.DataFrame(data["top_products"])

        # Calculate metrics
        total_products = stock_levels["product_count"].sum()
        in_stock = stock_levels[stock_levels["stock_status"] == "instock"][
            "total_quantity"
        ].sum()
        top_product = (
            top_products.iloc[0]["product_name"] if not top_products.empty else "ندارد"
        )
        categories_count = len(category_perf)

        return [
            metric_card("کل محصولات", f"{total_products:,}", "#28a745"),
            metric_card("موجودی در انبار", f"{in_stock:,}", "#17a2b8"),
            metric_card(
                "پرفروش‌ترین محصول",
                top_product[:20] + "..." if len(top_product) > 20 else top_product,
                "#ffc107",
            ),
            metric_card("دسته‌بندی‌ها", f"{categories_count}", "#dc3545"),
        ]
    except KeyError as e:
        logger.error("Missing key in data dictionary: %s", str(e))
        return [metric_card("خطا", "داده ناقص", "#dc3545")] * 4
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error in update_metrics: %s", str(e))
        return [metric_card("خطا", "خطای سیستمی", "#dc3545")] * 4


@callback(
    Output("category-performance-chart", "figure"), 
    Input("product-data-store", "data")
)
def update_category_performance_chart(data):
    if not data or not data.get("category_performance"):
        logger.warning("No category performance data available for chart")
        return go.Figure()

    try:
        df = pd.DataFrame(data["category_performance"])
        
        # Create formatted revenue column with comma-separated thousands
        df["formatted_revenue"] = df["revenue_in_category"].apply(
            lambda x: f"{x:,.0f}".replace(",", "٬")  # Uses Eastern Arabic comma
        )
        
        fig = px.bar(
            df,
            x="category_name",
            y="revenue_in_category",  # Keep numeric for correct bar heights
            text="formatted_revenue",  # Display formatted values
            title="عملکرد دسته‌بندی‌ها بر اساس درآمد",
            labels={
                "revenue_in_category": "درآمد (تومان)",
                "category_name": "دسته‌بندی",
            },
            color="revenue_in_category",
            color_continuous_scale="Greens",
        )

        # Apply consistent styling
        fig.update_layout(
            title={
                "text": "عملکرد دسته‌بندی‌ها بر اساس درآمد",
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
                "categoryorder": "total descending",
            },
            yaxis={
                "showgrid": True,
                "gridcolor": GRID_COLOR,
                "linecolor": "#ddd",
                "mirror": True,
                "title_font": {"size": 14},
                "tickformat": ",.0f",  # Format y-axis ticks with commas
            },
        )
        
        # Customize text display on bars
        fig.update_traces(
            textposition="outside",
            texttemplate="%{text}",
            textfont={
                "family": FONT_FAMILY,
                "size": 12,
                "color": NEUTRAL_COLOR
            },
            # Format hover text with commas
            hovertemplate=(
                "<b>%{x}</b><br>"
                "درآمد: %{y:,.0f} تومان"
                "<extra></extra>"
            )
        )

        return fig
    except KeyError as e:
        logger.error("Missing required column in category performance data: %s", str(e))
        return go.Figure()
    except Exception as e:
        logger.error("Error creating category performance chart: %s", str(e))
        return go.Figure()

@callback(
    Output("attribute-popularity-chart", "figure"), Input("product-data-store", "data")
)
def update_attribute_popularity_chart(data):
    """Update the product attributes popularity chart.

    Creates a bar chart showing popularity of product attributes based on units sold.

    Args:
        data (dict): Cached product data from dcc.Store

    Returns:
        go.Figure: Plotly figure object for the bar chart
    """
    if not data or not data.get("attribute_popularity"):
        logger.warning("No attribute popularity data available for chart")
        return go.Figure()

    try:
        df = pd.DataFrame(data["attribute_popularity"])

        # Clean the data
        df["units_sold"] = pd.to_numeric(df["units_sold"], errors="coerce")
        df = df.dropna(subset=["attribute_name", "units_sold"])

        if df.empty:
            logger.warning("No valid data for attribute popularity chart")
            fig = go.Figure()
            fig.update_layout(
                title={
                    "text": "داده‌ای برای نمایش وجود ندارد",
                    "x": 0.5,
                    "font": {"size": 18, "family": FONT_FAMILY},
                }
            )
            return fig

        fig = px.bar(
            df,
            x="attribute_name",
            y="units_sold",
            title="محبوبیت ویژگی‌های محصول",
            labels={"units_sold": "تعداد فروش", "attribute_name": "ویژگی محصول"},
            color="units_sold",
            color_continuous_scale="Purples",
        )

        # Apply consistent styling
        fig.update_layout(
            title={
                "text": "محبوبیت ویژگی‌های محصول",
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
                "categoryorder": "total descending",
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
        logger.error("Missing required column in attribute popularity data: %s", str(e))
        return go.Figure()
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error creating attribute popularity chart: %s", str(e))
        return go.Figure()


@callback(
    Output("top-products-table", "data"),
    Output("top-products-table", "columns"),
    Input("product-data-store", "data"),
)
def update_top_products_table(data):
    """Update the top products data table.

    Formats and displays the top selling products in a sortable table.

    Args:
        data (dict): Cached product data from dcc.Store

    Returns:
        tuple: (data records, column definitions) for the DataTable
    """
    if not data or not data.get("top_products"):
        logger.warning("No top products data available for table")
        return [], []

    try:
        df = pd.DataFrame(data["top_products"])

        # Format numeric columns
        if "net_revenue" in df.columns:
            df["net_revenue"] = df["net_revenue"].apply(lambda x: f"{x:,.0f}")

        # Create columns for DataTable
        columns = [
            {"name": "نام محصول", "id": "product_name"},
            {"name": "تعداد فروش", "id": "total_quantity"},
            {"name": "درآمد خالص (تومان)", "id": "net_revenue"},
        ]

        return df.to_dict("records"), columns
    except KeyError as e:
        logger.error("Missing required column in top products data: %s", str(e))
        return [], []
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error processing top products table: %s", str(e))
        return [], []


@callback(
    Output("product-search-data-store", "data"),
    Output("product-purchase-details-table", "data"),
    Output("product-purchase-details-table", "columns"),
    Input("product-search-button", "n_clicks"),
    Input("product-search-input", "n_submit"),
    State("product-year-filter", "value"),
    State("product-search-input", "value"),
    prevent_initial_call=True,
)
def search_product(n_clicks, n_submit, selected_year, product_name):
    """Handle product search functionality.

    Fetches and displays purchase details for a specific product.

    Args:
        n_clicks (int): Number of times search button was clicked
        n_submit (int): Number of times enter was pressed in search input
        selected_year (int): Currently selected year filter
        product_name (str): Product name to search for

    Returns:
        tuple: (cached data, table data, table columns)
    """
    ctx = dash.callback_context
    if not ctx.triggered or (not n_clicks and not n_submit):
        logger.debug("Search callback not triggered by user action")
        return no_update, no_update, no_update

    if not product_name:
        logger.warning("Product search called without product name")
        return no_update, no_update, no_update

    if not selected_year:
        logger.warning("Product search called without selected year")
        return no_update, no_update, no_update

    if not DB_ENGINE:
        logger.error("Database engine not available for product search")
        return no_update, no_update, no_update

    try:
        df = get_product_purchase_details(DB_ENGINE, product_name, selected_year)

        # Format the purchase_date to string for display
        if "purchase_date" in df.columns:
            df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")
            df["purchase_date"] = df["purchase_date"].dt.strftime("%Y-%m-%d %H:%M:%S")

        # Create columns for DataTable
        columns = [
            {"name": "تاریخ خرید", "id": "purchase_date"},
            {"name": "نام مشتری", "id": "customer_name"},
            {"name": "ایمیل", "id": "customer_email"},
            {"name": "تلفن", "id": "phone"},
            {"name": "محصولات خریداری شده", "id": "purchased_products"},
            {"name": "تعداد محصول جستجو شده", "id": "searched_product_qty"},
        ]

        logger.info(
            "Found %d purchase records for product '%s' in year %s",
            len(df),
            product_name,
            selected_year,
        )
        return df.to_dict("records"), df.to_dict("records"), columns
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error searching for product '%s': %s", product_name, str(e))
        return no_update, no_update, no_update


@callback(
    Output("download-product-purchase-details", "data"),
    Input("export-product-purchase-details", "n_clicks"),
    State("product-search-data-store", "data"),
    prevent_initial_call=True,
)
def export_product_purchase_details(n_clicks, data):
    """Export product search results to Excel.

    Generates an Excel file containing purchase details for the searched product.

    Args:
        n_clicks (int): Number of times export button was clicked
        data (list): Cached search data from dcc.Store

    Returns:
        dcc.send_bytes: Excel file download
    """
    if n_clicks is None or not data:
        logger.warning("Export called without valid data")
        return no_update

    try:
        df = pd.DataFrame(data)

        # Create a filename
        filename = f"product_purchase_details_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

        # Create an in-memory Excel file
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
            df.to_excel(writer, index=False, sheet_name="Product Purchases")
            worksheet = writer.sheets["Product Purchases"]
            worksheet.right_to_left()

        buffer.seek(0)
        logger.info("Exported %d purchase records to Excel", len(df))
        return dcc.send_bytes(buffer.getvalue(), filename)
    except Exception as e:  # pylint: disable=broad-except
        logger.error("Error exporting purchase details: %s", str(e))
        return no_update


@callback(
    Output("export-product-purchase-details", "style"),
    Input("product-purchase-details-table", "data"),
)
def toggle_export_button(table_data):
    """Show/hide export button based on table data presence.

    Args:
        table_data (list): Current data in the purchase details table

    Returns:
        dict: CSS style properties for the export button
    """
    if table_data and len(table_data) > 0:
        logger.debug("Showing export button")
        return {"display": "block"}  # Show button
    logger.debug("Hiding export button")
    return {"display": "none"}  # Hide button
