"""
Metrics visualization components for Dash application.
Provides reusable metric cards with loading states and error handling.
"""

from dash import html, dcc
import dash_bootstrap_components as dbc


def metric_card(title, value, color="#0d6efd", trend=None, icon=None):
    """
    Create a modern metric card with optional trend indicator and icon.

    Args:
        title (str): Card title text
        value (str/int/float): Main metric value to display
        color (str): Border color and accent color (default: #0d6efd)
        trend (dict): Dictionary with 'direction' (up/down) and 'value' (percentage)
        icon (str): CSS classes for icon (e.g., "bi bi-graph-up")

    Returns:
        dbc.Card: Styled metric card component

    Raises:
        ValueError: If trend direction is not 'up' or 'down'
    """
    if trend and trend.get("direction") not in ("up", "down"):
        raise ValueError("Trend direction must be either 'up' or 'down'")

    trend_element = None
    if trend:
        trend_color = "#28a745" if trend.get("direction") == "up" else "#dc3545"
        trend_icon = (
            "bi bi-arrow-up" if trend.get("direction") == "up" else "bi bi-arrow-down"
        )
        trend_element = html.Span(
            [
                html.I(className=trend_icon, style={"marginLeft": "5px"}),
                f"{trend.get('value')}%",
            ],
            style={"color": trend_color, "fontSize": "0.9rem"},
        )

    icon_element = (
        html.Div(className=icon, style={"fontSize": "1.5rem"}) if icon else None
    )

    return dbc.Card(
        className="metric-card h-100",
        style={
            "borderLeft": f"4px solid {color}",
            "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
            "transition": "all 0.3s ease",
        },
        children=[
            dbc.CardBody(
                [
                    html.Div(
                        className="d-flex justify-content-between align-items-start",
                        children=[
                            html.Div(
                                [
                                    html.H5(
                                        title,
                                        className="metric-title text-muted mb-2",
                                        style={"fontWeight": "600"},
                                    ),
                                    html.Div(
                                        className="d-flex align-items-end",
                                        children=[
                                            html.H3(
                                                value,
                                                className="metric-value mb-0",
                                                style={"fontWeight": "700"},
                                            ),
                                            (
                                                html.Small(
                                                    trend_element, className="mb-1 ms-2"
                                                )
                                                if trend_element
                                                else None
                                            ),
                                        ],
                                    ),
                                ]
                            ),
                            icon_element,
                        ],
                    )
                ]
            )
        ],
    )


def loading_card(id=None, title=None, color="#0d6efd", icon=None):
    """
    Create a loading metric card with skeleton loader.

    Args:
        id (str): Component ID for Dash callbacks
        title (str): Card title text
        color (str): Border color (default: #0d6efd)
        icon (str): CSS classes for icon

    Returns:
        dcc.Loading: Loading component with skeleton UI
    """
    return dcc.Loading(
        type="circle",
        color=color,
        children=html.Div(
            id=id,
            className="metric-card h-100",
            style={
                "borderLeft": f"4px solid {color}",
                "boxShadow": "0 4px 6px rgba(0,0,0,0.05)",
            },
            children=[
                html.Div(
                    className="card-body",
                    children=[
                        html.Div(
                            className="d-flex justify-content-between align-items-start",
                            children=[
                                html.Div(
                                    [
                                        html.H5(
                                            title or "Loading...",
                                            className="metric-title text-muted mb-2",
                                            style={"fontWeight": "600"},
                                        ),
                                        html.Div(
                                            className="d-flex align-items-end",
                                            children=[
                                                html.Div(
                                                    className="skeleton-loader",
                                                    style={
                                                        "height": "32px",
                                                        "width": "120px",
                                                        "borderRadius": "4px",
                                                    },
                                                )
                                            ],
                                        ),
                                    ]
                                ),
                                (
                                    html.Div(
                                        className="skeleton-loader",
                                        style={
                                            "height": "24px",
                                            "width": "24px",
                                            "borderRadius": "50%",
                                        },
                                    )
                                    if icon
                                    else None
                                ),
                            ],
                        )
                    ],
                )
            ],
        ),
    )
