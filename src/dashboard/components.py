"""Reusable dashboard UI components."""

from typing import Any

from dash import dash_table, dcc, html

from src.dashboard.theme import (
    CARD_STYLE,
    COLORS,
    HEADER_STYLE,
    METRIC_CARD_STYLE,
    RISK_COLORS,
    SEVERITY_COLORS,
)


def create_metric_card(title: str, value: str | int, color: str, icon: str, card_id: str = "") -> html.Div:
    """Create a metric summary card with gradient accent.

    Args:
        title: Card title label.
        value: Display value (number or string).
        color: Accent color for the card.
        icon: Unicode icon character.
        card_id: Optional HTML id for callbacks.

    Returns:
        Dash HTML Div component.
    """
    return html.Div(
        className="card-glow",
        id=card_id or f"metric-{title.lower().replace(' ', '-')}",
        style={
            **METRIC_CARD_STYLE,
            "borderTop": f"3px solid {color}",
        },
        children=[
            html.Div(
                style={
                    "position": "absolute",
                    "top": "0",
                    "left": "0",
                    "right": "0",
                    "height": "3px",
                    "background": f"linear-gradient(90deg, {color}, transparent)",
                },
            ),
            html.Div(icon, style={"fontSize": "2rem", "marginBottom": "8px", "opacity": "0.7"}),
            html.Div(str(value), className="metric-value"),
            html.Div(
                title,
                style={
                    "color": COLORS["text_secondary"],
                    "fontSize": "0.85rem",
                    "marginTop": "8px",
                    "textTransform": "uppercase",
                    "letterSpacing": "1.5px",
                    "fontWeight": "500",
                },
            ),
        ],
    )


def create_risk_badge(risk_level: str) -> html.Span:
    """Create a styled risk level badge.

    Args:
        risk_level: Risk level string (Critical, High, Medium, Low, Clean).

    Returns:
        Dash HTML Span component.
    """
    risk_style = RISK_COLORS.get(risk_level, RISK_COLORS["Clean"])
    return html.Span(
        risk_level,
        style={
            "backgroundColor": risk_style["bg"],
            "color": risk_style["text"],
            "border": f"1px solid {risk_style['border']}",
            "borderRadius": "20px",
            "padding": "4px 14px",
            "fontSize": "0.75rem",
            "fontWeight": "600",
            "letterSpacing": "0.5px",
        },
    )


def create_device_table(data: list[dict[str, Any]]) -> dash_table.DataTable:
    """Create the main device scan results data table.

    Args:
        data: List of scan result dictionaries.

    Returns:
        Dash DataTable component.
    """
    columns = [
        {"name": "Device", "id": "device_hostname"},
        {"name": "Firmware", "id": "firmware_detected"},
        {"name": "Model", "id": "model_detected"},
        {"name": "Vulns", "id": "vulnerability_count"},
        {"name": "Critical", "id": "critical_count"},
        {"name": "CVSS Max", "id": "max_cvss"},
        {"name": "Risk", "id": "risk_level"},
        {"name": "Status", "id": "status"},
        {"name": "Last Scan", "id": "scan_timestamp"},
    ]

    style_data_conditional = [
        {
            "if": {"filter_query": "{risk_level} = Critical"},
            "backgroundColor": "rgba(255, 0, 64, 0.08)",
        },
        {
            "if": {"filter_query": "{risk_level} = High"},
            "backgroundColor": "rgba(255, 107, 0, 0.08)",
        },
        {
            "if": {"filter_query": "{risk_level} = Clean"},
            "backgroundColor": "rgba(0, 255, 136, 0.05)",
        },
        {
            "if": {"column_id": "vulnerability_count", "filter_query": "{vulnerability_count} > 0"},
            "color": COLORS["accent_red"],
            "fontWeight": "bold",
        },
    ]

    return dash_table.DataTable(
        id="device-table",
        columns=columns,
        data=data,
        sort_action="native",
        filter_action="native",
        page_size=20,
        row_selectable="single",
        style_table={"overflowX": "auto"},
        style_cell={
            "textAlign": "left",
            "padding": "12px 16px",
            "fontSize": "0.85rem",
            "fontFamily": "'Inter', sans-serif",
            "border": "none",
            "borderBottom": f"1px solid {COLORS['border']}",
        },
        style_header={
            "backgroundColor": COLORS["bg_secondary"],
            "color": COLORS["accent_cyan"],
            "fontWeight": "600",
            "textTransform": "uppercase",
            "fontSize": "0.75rem",
            "letterSpacing": "1px",
            "borderBottom": f"2px solid {COLORS['border']}",
        },
        style_data={
            "backgroundColor": COLORS["bg_card"],
            "color": COLORS["text_primary"],
        },
        style_data_conditional=style_data_conditional,
        style_filter={
            "backgroundColor": COLORS["bg_secondary"],
            "color": COLORS["text_primary"],
        },
    )


def create_severity_chart_placeholder() -> dcc.Graph:
    """Create a placeholder for the severity distribution chart.

    Returns:
        Dash Graph component with empty figure.
    """
    return dcc.Graph(
        id="severity-chart",
        config={"displayModeBar": False},
        style={"height": "300px"},
    )


def create_vendor_chart_placeholder() -> dcc.Graph:
    """Create a placeholder for the vendor distribution chart.

    Returns:
        Dash Graph component with empty figure.
    """
    return dcc.Graph(
        id="vendor-chart",
        config={"displayModeBar": False},
        style={"height": "300px"},
    )


def create_timeline_chart_placeholder() -> dcc.Graph:
    """Create a placeholder for the vulnerability trend timeline.

    Returns:
        Dash Graph component with empty figure.
    """
    return dcc.Graph(
        id="timeline-chart",
        config={"displayModeBar": False},
        style={"height": "350px"},
    )


def create_header() -> html.Div:
    """Create the dashboard header bar.

    Returns:
        Dash HTML Div component.
    """
    return html.Div(
        style={
            "display": "flex",
            "justifyContent": "space-between",
            "alignItems": "center",
            "padding": "20px 32px",
            "borderBottom": f"1px solid {COLORS['border']}",
            "backgroundColor": "rgba(10, 14, 39, 0.8)",
            "backdropFilter": "blur(10px)",
            "position": "sticky",
            "top": "0",
            "zIndex": "100",
        },
        children=[
            html.Div(
                children=[
                    html.H1(
                        [
                            html.Span("\u26a1 ", style={"color": COLORS["accent_cyan"]}),
                            "Firmware Vulnerability Checker",
                        ],
                        style={
                            **HEADER_STYLE,
                            "fontSize": "1.5rem",
                            "margin": "0",
                            "background": f"linear-gradient(135deg, {COLORS['accent_cyan']}, {COLORS['accent_purple']})",
                            "-webkit-background-clip": "text",
                            "-webkit-text-fill-color": "transparent",
                        },
                    ),
                    html.P(
                        "Network Security Monitoring Dashboard",
                        style={
                            "color": COLORS["text_muted"],
                            "margin": "4px 0 0 0",
                            "fontSize": "0.8rem",
                            "letterSpacing": "2px",
                            "textTransform": "uppercase",
                        },
                    ),
                ],
            ),
            html.Div(
                children=[
                    html.Button(
                        ["\u25b6 ", "Scan Now"],
                        id="btn-scan-now",
                        style={
                            "background": f"linear-gradient(135deg, {COLORS['accent_cyan']}, {COLORS['accent_purple']})",
                            "border": "none",
                            "borderRadius": "8px",
                            "color": "#fff",
                            "padding": "10px 24px",
                            "fontSize": "0.85rem",
                            "fontWeight": "600",
                            "cursor": "pointer",
                            "letterSpacing": "0.5px",
                            "marginRight": "12px",
                        },
                    ),
                    html.Button(
                        ["\u21bb ", "Refresh"],
                        id="btn-refresh",
                        style={
                            "backgroundColor": "transparent",
                            "border": f"1px solid {COLORS['border']}",
                            "borderRadius": "8px",
                            "color": COLORS["text_secondary"],
                            "padding": "10px 24px",
                            "fontSize": "0.85rem",
                            "fontWeight": "500",
                            "cursor": "pointer",
                        },
                    ),
                ],
            ),
        ],
    )
