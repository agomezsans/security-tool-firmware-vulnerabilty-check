"""Dashboard theme constants and styling."""

# Color palette — futuristic cyber/neon theme
COLORS = {
    "bg_primary": "#0a0e27",
    "bg_secondary": "#111633",
    "bg_card": "#161b40",
    "bg_card_hover": "#1c2252",
    "accent_cyan": "#00f0ff",
    "accent_purple": "#a855f7",
    "accent_pink": "#ff0080",
    "accent_green": "#00ff88",
    "accent_orange": "#ff8c00",
    "accent_red": "#ff0040",
    "accent_yellow": "#ffb800",
    "text_primary": "#e0e6ff",
    "text_secondary": "#8890b5",
    "text_muted": "#5a6080",
    "border": "#2a3060",
    "border_glow": "rgba(0, 240, 255, 0.3)",
    "gradient_start": "#0a0e27",
    "gradient_end": "#1a1040",
}

# Severity-specific colors
SEVERITY_COLORS = {
    "critical": "#ff0040",
    "high": "#ff6b00",
    "medium": "#ffb800",
    "low": "#00c8ff",
    "none": "#00ff88",
    "clean": "#00ff88",
    "unknown": "#888888",
}

# Risk level badge colors
RISK_COLORS = {
    "Critical": {"bg": "rgba(255, 0, 64, 0.15)", "border": "#ff0040", "text": "#ff0040"},
    "High": {"bg": "rgba(255, 107, 0, 0.15)", "border": "#ff6b00", "text": "#ff6b00"},
    "Medium": {"bg": "rgba(255, 184, 0, 0.15)", "border": "#ffb800", "text": "#ffb800"},
    "Low": {"bg": "rgba(0, 200, 255, 0.15)", "border": "#00c8ff", "text": "#00c8ff"},
    "Clean": {"bg": "rgba(0, 255, 136, 0.15)", "border": "#00ff88", "text": "#00ff88"},
}

# Common CSS styles
CARD_STYLE: dict = {
    "backgroundColor": COLORS["bg_card"],
    "border": f"1px solid {COLORS['border']}",
    "borderRadius": "16px",
    "padding": "24px",
    "marginBottom": "16px",
    "boxShadow": "0 4px 24px rgba(0, 0, 0, 0.3)",
    "transition": "all 0.3s ease",
}

METRIC_CARD_STYLE: dict = {
    **CARD_STYLE,
    "textAlign": "center",
    "position": "relative",
    "overflow": "hidden",
}

HEADER_STYLE: dict = {
    "color": COLORS["text_primary"],
    "fontWeight": "700",
    "letterSpacing": "0.5px",
}

GLOBAL_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: linear-gradient(135deg, #0a0e27 0%, #1a1040 50%, #0a0e27 100%);
    background-attachment: fixed;
    color: #e0e6ff;
    min-height: 100vh;
}

.metric-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2.5rem;
    font-weight: 700;
    background: linear-gradient(135deg, #00f0ff, #a855f7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.card-glow:hover {
    border-color: rgba(0, 240, 255, 0.4) !important;
    box-shadow: 0 0 20px rgba(0, 240, 255, 0.1), 0 4px 24px rgba(0, 0, 0, 0.3) !important;
}

.dash-table-container .dash-spreadsheet-container .dash-spreadsheet-inner td {
    background-color: #161b40 !important;
    color: #e0e6ff !important;
    border-color: #2a3060 !important;
    font-family: 'Inter', sans-serif !important;
}

.dash-table-container .dash-spreadsheet-container .dash-spreadsheet-inner th {
    background-color: #111633 !important;
    color: #00f0ff !important;
    border-color: #2a3060 !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    font-size: 0.75rem !important;
    letter-spacing: 1px !important;
}

.Select-control {
    background-color: #161b40 !important;
    border-color: #2a3060 !important;
}

.Select-menu-outer {
    background-color: #161b40 !important;
    border-color: #2a3060 !important;
}

::-webkit-scrollbar {
    width: 8px;
}
::-webkit-scrollbar-track {
    background: #0a0e27;
}
::-webkit-scrollbar-thumb {
    background: #2a3060;
    border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
    background: #3a4080;
}
"""
