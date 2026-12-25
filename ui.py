# ui.py
# Styling, colors, icons, and HTML helpers for CineMatch.
# UI layout and theme styling; recommendation logic is in cinematch.py.

import html
import math
import re
from urllib.parse import quote

FONT = "Plus Jakarta Sans"
MODES = {
    "light": {
        "bg": "#F5FAFE", "side": "#FFFFFF", "card": "#FFFFFF", "primary": "#168AC4", "primary2": "#38A9DF",
        "hover": "#0878B2", "light": "#E5F5FF", "active": "#DDF2FF", "head": "#10243E", "text": "#334155",
        "muted": "#64748B", "border": "#E5EEF5", "star": "#F5B942", "soft": "#F3FAFF", "navicon": "#6B8BA4",
        "hero": "linear-gradient(105deg, #F7FCFF 0%, #E3F4FE 45%, #C6E8FC 100%)", "art": "1",
        "tile": "linear-gradient(160deg, #EDF8FF 0%, #CFEBFC 100%)", "shadow": "rgba(16,36,62,.06)",
        "chart": ["#168AC4", "#38A9DF", "#7CC6EC", "#2FB5A5", "#E0B45C", "#A9D8F2", "#CBD5E1"],
    },
    "dark": {
        "bg": "#0F1724", "side": "#121C2A", "card": "#17212F", "primary": "#4FA9DE", "primary2": "#38A9DF",
        "hover": "#2F95CF", "light": "#1D3247", "active": "#1F3A55", "head": "#F1F5F9", "text": "#CBD5E1",
        "muted": "#94A3B8", "border": "#263244", "star": "#F5B942", "soft": "#1A2636", "navicon": "#8DA2B8",
        "hero": "linear-gradient(105deg, #132033 0%, #17304A 50%, #1E4A6E 100%)", "art": ".9",
        "tile": "linear-gradient(160deg, #1B2C40 0%, #21405E 100%)", "shadow": "rgba(0,0,0,.25)",
        "chart": ["#4FA9DE", "#7CC6EC", "#2FB5A5", "#E0B45C", "#A9D8F2", "#64748B", "#475569"],
    },
}

# Lucide icons (lucide.dev, ISC licence)
L = {
    "home": '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "trophy": '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
    "film": '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M7 3v18"/><path d="M3 7.5h4"/><path d="M3 12h18"/><path d="M3 16.5h4"/><path d="M17 3v18"/><path d="M17 7.5h4"/><path d="M17 16.5h4"/>',
    "heart": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
    "userplus": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><line x1="19" x2="19" y1="8" y2="14"/><line x1="22" x2="16" y1="11" y2="11"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "trend": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "moon": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
    "arrow": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "left": '<path d="m15 18-6-6 6-6"/>', "right": '<path d="m9 18 6-6-6-6"/>',
    "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
    "pie": '<path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "sparkles": '<path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/>',
    "clapper": '<path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3Z"/><path d="m6.2 5.3 3.1 3.9"/><path d="m12.4 3.4 3.1 4"/><path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>',
    "tag": '<path d="M12 2H2v10l9.29 9.29c.94.94 2.48.94 3.42 0l6.58-6.58c.94-.94.94-2.48 0-3.42L12 2Z"/><path d="M7 7h.01"/>',
    "grid": '<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>',
    "calendar": '<rect width="18" height="18" x="3" y="4" rx="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/>',
    "sigma": '<path d="M18 7V4H6l6 8-6 8h12v-3"/>',
    "gauge": '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
}
NAV_ICONS = ["home", "chart", "trophy", "film", "heart", "userplus", "users", "trend"]


def icon(n, s=20, c="currentColor", w=1.9, fill="none"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="{fill}" '
            f'stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{L[n]}</svg>')


def _mask(n):
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' "
           f"stroke-linecap='round' stroke-linejoin='round'>{L[n]}</svg>")
    return "url(\"data:image/svg+xml," + quote(svg) + "\")"


def _mask_rule(sel, n, color):
    m = _mask(n)
    return (f"{sel}{{content:'';width:20px;height:20px;flex-shrink:0;background-color:{color};"
            f"-webkit-mask:{m} no-repeat center / contain;mask:{m} no-repeat center / contain;}}")


def esc(s):
    return html.escape(str(s))


def short_title(title):
    """'Matrix, The (1999)' -> 'The Matrix'"""
    t = re.sub(r"\s*\(\d{4}\)\s*$", "", str(title))
    m = re.match(r"^(.*), (The|A|An)$", t)
    return f"{m.group(2)} {m.group(1)}" if m else t


def css(t):
    fonts = "".join(f"@font-face{{font-family:'{FONT}';font-weight:{w};font-display:swap;"
                    f"src:url('app/static/fonts/plus-jakarta-sans-latin-{w}-normal.woff2') format('woff2');}}"
                    for w in (400, 500, 600, 700, 800))
    nav = "".join(f".st-key-nav{i} [data-testid='stPageLink'] a:before, .st-key-nav{i}_on [data-testid='stPageLink'] a:before"
                  f"{{-webkit-mask-image:{_mask(n)};mask-image:{_mask(n)};}}" for i, n in enumerate(NAV_ICONS))
    search_svg = quote(icon("search", 19, t["muted"]))
    return f"""<style>
{fonts}
html, body, .stApp, .stMarkdown, [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *, p, label, input, button,
textarea, .react-aria-ComboBox, [role="option"], [data-baseweb] {{ font-family: '{FONT}', 'Segoe UI', sans-serif !important; }}
[data-testid="stIconMaterial"] {{ font-family: 'Material Symbols Rounded' !important; }}
.stApp {{ background: {t['bg']}; color: {t['text']}; }}
[data-testid="stHeader"] {{ background: transparent; height: 0; }}
.block-container, [data-testid="stMainBlockContainer"] {{ padding: 28px 40px 0 !important; max-width: 1480px; }}
[data-testid="stVerticalBlock"] {{ gap: 24px; }}
[data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
.stMarkdown p {{ margin: 0; }}
p, li, label {{ color: {t['text']}; }}
a, a:hover {{ text-decoration: none !important; }}
[data-testid="stCaptionContainer"] p {{ color: {t['muted']}; font-size: 13.5px; }}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {{ background: {t['side']}; border-right: 1px solid {t['border']}; box-shadow: 4px 0 24px {t['shadow']};
    min-width: 252px !important; max-width: 252px !important; }}
[data-testid="stSidebarHeader"] {{ height: 6px; padding: 0; }}
[data-testid="stSidebarContent"] {{ padding: 0 18px; }}
[data-testid="stSidebarUserContent"] {{ padding: 14px 0 24px !important; }}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap: 8px; }}
[data-testid="stSidebar"] [data-testid="stElementContainer"] {{ margin-top: 0 !important; margin-bottom: 0 !important; }}
.logo {{ display: flex; align-items: center; gap: 11px; padding: 0 8px 30px; }}
.logo .w {{ font-weight: 800; font-size: 25px; color: {t['head']}; letter-spacing: -.4px; }} .logo .w b {{ color: {t['primary']}; font-weight: 800; }}
[class*="st-key-nav"] [data-testid="stPageLink"] a {{ height: 48px; display: flex; align-items: center; gap: 14px; padding: 0 14px;
    margin: 0; border-radius: 12px; background: transparent; transition: background .25s; }}
[class*="st-key-nav"] [data-testid="stPageLink"] a:before {{ content: ""; width: 21px; height: 21px; flex-shrink: 0; background-color: {t['navicon']};
    -webkit-mask-size: contain; mask-size: contain; -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat; transition: background-color .25s; }}
[class*="st-key-nav"] [data-testid="stPageLink"] a > span:has([data-testid="stIconMaterial"]) {{ display: none; }}
[class*="st-key-nav"] [data-testid="stPageLink"] a p, [class*="st-key-nav"] [data-testid="stPageLink"] a span {{
    color: {t['text']} !important; font-size: 16px !important; font-weight: 500; transition: color .25s; }}
[class*="st-key-nav"] [data-testid="stPageLink"] a:hover {{ background: {t['soft']}; }}
[class*="st-key-nav"] [data-testid="stPageLink"] a:hover:before {{ background-color: {t['primary']}; }}
[class*="st-key-nav"] [data-testid="stPageLink"] a:hover p, [class*="st-key-nav"] [data-testid="stPageLink"] a:hover span {{ color: {t['primary']} !important; }}
[class*="st-key-nav"][class*="_on"] [data-testid="stPageLink"] a {{ background: {t['active']} !important; }}
[class*="st-key-nav"][class*="_on"] [data-testid="stPageLink"] a:before {{ background-color: {t['primary']} !important; }}
[class*="st-key-nav"][class*="_on"] [data-testid="stPageLink"] a p, [class*="st-key-nav"][class*="_on"] [data-testid="stPageLink"] a span {{
    color: {t['head']} !important; font-weight: 700 !important; }}
{nav}
.sep {{ height: 1px; background: {t['border']}; margin: 16px 6px; }}
.st-key-cta {{ background: {t['soft']}; border: 1px solid {t['border']}; border-radius: 16px; padding: 18px 16px 16px; gap: 14px !important; }}
.cta .h {{ font-weight: 700; font-size: 15px; color: {t['head']}; line-height: 1.3; }}
.cta .p {{ font-size: 13px; color: {t['muted']}; margin-top: 6px; line-height: 1.45; }}
.st-key-cta [data-testid="stPageLink"] a {{ background: {t['primary']}; border-radius: 12px; height: 44px; justify-content: center; gap: 9px;
    box-shadow: 0 6px 16px rgba(22,138,196,.25); transition: background .25s, transform .25s, box-shadow .25s; }}
.st-key-cta [data-testid="stPageLink"] a:hover {{ background: {t['hover']}; transform: translateY(-2px); }}
.st-key-cta [data-testid="stPageLink"] a p, .st-key-cta [data-testid="stPageLink"] a span {{ color: #FFF !important; font-weight: 700; font-size: 14.5px !important; }}
.st-key-cta [data-testid="stIconMaterial"] {{ font-size: 18px !important; }}

/* ---------- top bar ---------- */
.st-key-topbar {{ margin-bottom: 6px; }}
.st-key-topbar [data-testid="stHorizontalBlock"] {{ gap: 14px; justify-content: center; }}
.st-key-topbar .react-aria-ComboBox > div {{ height: 50px; border-radius: 999px !important; padding-left: 46px;
    background: {t['card']} url("data:image/svg+xml,{search_svg}") no-repeat 20px center !important; }}
.react-aria-ComboBox > div, [data-testid="stTextInputRootElement"], [data-baseweb="select"] > div {{
    background-color: {t['card']} !important; border: 1px solid {t['border']} !important; border-radius: 12px !important; min-height: 46px;
    box-shadow: 0 2px 10px {t['shadow']}; transition: border-color .25s, box-shadow .25s; }}
.react-aria-ComboBox > div:focus-within, [data-testid="stTextInputRootElement"]:focus-within, [data-baseweb="select"] > div:focus-within {{
    border-color: {t['primary2']} !important; box-shadow: 0 0 0 4px rgba(56,169,223,.16) !important; }}
.react-aria-ComboBox input, .stTextInput input {{ font-size: 15px !important; color: {t['head']} !important; background: transparent !important; }}
.stTextInput [data-baseweb="base-input"] {{ background: transparent !important; }}
input::placeholder {{ color: {t['muted']} !important; opacity: .85; }}
.react-aria-ComboBox svg {{ color: {t['muted']}; fill: {t['muted']}; }}
[role="listbox"], .react-aria-Popover, [data-baseweb="popover"] ul, [data-baseweb="menu"] {{ background: {t['card']} !important;
    border-radius: 12px !important; border-color: {t['border']} !important; }}
[role="option"] {{ color: {t['text']} !important; }}
[role="option"][data-focused="true"], [role="option"]:hover, [role="option"][aria-selected="true"] {{ background: {t['soft']} !important; }}
[data-baseweb="tag"] {{ background: {t['light']} !important; border-radius: 8px !important; }}
[data-baseweb="tag"] span {{ color: {t['head']} !important; font-weight: 600; }}
.stSelectbox label p, .stMultiSelect label p, .stTextInput label p, .stSlider label p {{ color: {t['head']} !important; font-size: 14px !important; font-weight: 600; }}
[data-testid="stSliderThumbValue"] {{ color: {t['primary']} !important; font-weight: 700; }}
[data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"] {{ color: {t['muted']} !important; }}
.st-key-mode .stButton button {{ display: flex; align-items: center; justify-content: center; width: 50px; height: 50px; min-height: 50px; padding: 0;
    border-radius: 50%; border: 1px solid {t['border']}; background: {t['card']}; box-shadow: none; transition: background .25s, border-color .25s; }}
.st-key-mode .stButton button:hover {{ background: {t['soft']}; border-color: {t['primary2']}; transform: none; }}
.st-key-mode button > div, .st-key-prev button > div, .st-key-next button > div {{ display: none; }}
{_mask_rule('.st-key-mode button:before', 'moon' if t['card'] == '#FFFFFF' else 'sun', t['text'])}

/* ---------- buttons ---------- */
.stButton button, .stFormSubmitButton button {{ background: {t['primary']}; border: none; border-radius: 12px; min-height: 46px; padding: 0 26px;
    box-shadow: 0 4px 12px rgba(22,138,196,.22); transition: background .25s, transform .25s, box-shadow .25s; }}
.stButton button p, .stFormSubmitButton button p {{ color: #FFFFFF !important; font-weight: 700; font-size: 15px; }}
.stButton button:hover, .stFormSubmitButton button:hover {{ background: {t['hover']}; transform: translateY(-2px); box-shadow: 0 8px 20px rgba(22,138,196,.3); }}
.stFormSubmitButton button:disabled {{ background: {t['border']}; box-shadow: none; transform: none; }}
.stFormSubmitButton button:disabled p {{ color: {t['muted']} !important; }}
.bt {{ display: inline-flex; align-items: center; gap: 9px; white-space: nowrap; background: {t['primary']}; color: #fff !important; font-weight: 700;
    font-size: 15px; padding: 13px 24px; border-radius: 12px; box-shadow: 0 6px 16px rgba(22,138,196,.26); transition: background .25s, transform .25s, box-shadow .25s; }}
.bt:hover {{ background: {t['hover']}; transform: translateY(-2px); box-shadow: 0 10px 22px rgba(22,138,196,.32); }}
.bt svg {{ transition: transform .25s; }} .bt:hover svg {{ transform: translateX(3px); }}
.lnk {{ white-space: nowrap; color: {t['primary']} !important; font-weight: 700; font-size: 14px; display: inline-flex; align-items: center; gap: 6px;
    transition: gap .25s, color .25s; }}
.lnk:hover {{ gap: 10px; color: {t['hover']} !important; }}

/* ---------- tabs ---------- */
.stTabs [role="tablist"] {{ gap: 6px; background: {t['soft']}; border: 1px solid {t['border']} !important; border-radius: 14px; padding: 6px;
    width: fit-content; max-width: 100%; flex-wrap: wrap; box-shadow: none; }}
.stTabs [role="tablist"]:after, .stTabs .react-aria-SelectionIndicator {{ display: none !important; }}
.stTabs [data-testid="stTab"] {{ height: 44px; padding: 0 20px; border-radius: 10px; background: transparent; display: flex; align-items: center;
    transition: background .25s; border: none !important; }}
.stTabs [data-testid="stTab"]:hover {{ background: {t['card']}; }}
.stTabs [data-testid="stTab"] p {{ color: {t['text']} !important; font-size: 14.5px; font-weight: 600; }}
.stTabs [data-testid="stTab"][aria-selected="true"] {{ background: {t['card']} !important; box-shadow: 0 2px 10px {t['shadow']}; }}
.stTabs [data-testid="stTab"][aria-selected="true"] p {{ color: {t['primary']} !important; }}
.stTabs [role="tabpanel"] {{ padding-top: 22px; }}

/* ---------- cards and panels ---------- */
.card, div[class*="st-key-card"], [data-testid="stForm"] {{ background: {t['card']}; border: 1px solid {t['border']}; border-radius: 18px;
    padding: 26px 28px; box-shadow: 0 4px 20px {t['shadow']}; }}
div[class*="st-key-card"] {{ gap: 18px !important; }}
[data-testid="stExpander"] details {{ background: {t['card']}; border: 1px solid {t['border']} !important; border-radius: 14px; }}
[data-testid="stExpander"] summary p {{ font-weight: 600; color: {t['head']}; font-size: 15px; }}
[data-testid="stExpander"] summary:hover p {{ color: {t['primary']}; }}
.ph {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 22px; gap: 10px; }}
.ph .t {{ display: flex; align-items: center; gap: 11px; font-weight: 700; font-size: 21px; color: {t['head']}; white-space: nowrap; }}
.ib {{ width: 38px; height: 38px; border-radius: 11px; background: {t['light']}; display: flex; align-items: center; justify-content: center;
    color: {t['primary']}; flex-shrink: 0; }}
.sec .sh {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 21px; color: {t['head']}; }}
.sec .sh svg {{ color: {t['primary']}; }}
.sec .sn {{ color: {t['muted']}; font-size: 14px; margin-top: 4px; }}
.sec.sm .sh {{ font-size: 18px; }}
.cap {{ font-size: 13px; color: {t['muted']}; margin-top: 20px; text-align: center; }}

/* ---------- page header (inner pages) ---------- */
.pgh {{ display: flex; align-items: center; gap: 20px; padding: 10px 0 2px; }}
.pgh .pi {{ width: 62px; height: 62px; border-radius: 18px; background: {t['light']}; border: 1px solid {t['border']}; display: flex;
    align-items: center; justify-content: center; flex-shrink: 0; color: {t['primary']}; }}
.pgh .k {{ color: {t['primary']}; text-transform: uppercase; letter-spacing: 1.6px; font-size: 12.5px; font-weight: 700; }}
.pgh .t {{ font-weight: 800; font-size: 33px; color: {t['head']}; letter-spacing: -.6px; line-height: 1.2; margin: 2px 0; }}
.pgh .s {{ color: {t['muted']}; font-size: 15px; }}
.note, .formula {{ display: flex; gap: 12px; align-items: flex-start; background: {t['soft']}; border: 1px solid {t['border']}; border-radius: 14px;
    padding: 14px 18px; color: {t['text']}; font-size: 15px; line-height: 1.6; }}
.note svg, .formula svg {{ flex-shrink: 0; margin-top: 3px; color: {t['primary']}; }}
.formula code {{ background: {t['card']}; color: {t['head']}; border-radius: 6px; padding: 2px 7px; font-size: 14px; }}

/* ---------- hero (home) ---------- */
.hero {{ position: relative; height: 400px; border-radius: 26px; overflow: hidden; border: 1px solid {t['border']}; background: {t['hero']}; }}
.hero img {{ position: absolute; right: 0; top: 0; height: 100%; width: 66%; object-fit: cover; object-position: 62% center; opacity: {t['art']};
    -webkit-mask-image: linear-gradient(90deg, transparent 0, #000 18%); mask-image: linear-gradient(90deg, transparent 0, #000 18%); }}
.hero .tx {{ position: absolute; left: 58px; top: 50%; transform: translateY(-62%); z-index: 1; }}
.hk {{ font-size: 24px; font-weight: 600; color: {t['head']}; }}
.hn {{ font-size: 48px; font-weight: 800; color: {t['head']}; letter-spacing: -1.2px; margin: 0 0 26px; line-height: 1.2; }}
.hn b {{ color: {t['primary']}; font-weight: 800; }}

/* ---------- stat cards ---------- */
.gl {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 20px; }}
.gl.float {{ position: relative; margin: -54px 34px 0; z-index: 2; }}
.g {{ background: {t['card']}; border: 1px solid {t['border']}; border-radius: 18px; padding: 20px 22px; display: flex; gap: 16px; align-items: center;
    box-shadow: 0 10px 28px {t['shadow']}; transition: transform .25s, box-shadow .25s; }}
.g:hover {{ transform: translateY(-3px); box-shadow: 0 16px 32px rgba(22,138,196,.14); }}
.g .i {{ width: 50px; height: 50px; border-radius: 14px; background: {t['light']}; display: flex; align-items: center; justify-content: center;
    color: {t['primary']}; flex-shrink: 0; }}
.g .v {{ font-size: 24px; font-weight: 800; color: {t['head']}; line-height: 1.2; }} .g .v.sm {{ font-size: 18px; }}
.g .l {{ font-size: 14px; color: {t['muted']}; }} .g .n {{ font-size: 12.5px; color: {t['muted']}; opacity: .85; margin-top: 2px; }}

/* ---------- home trending header ---------- */
.st-key-trhead [data-testid="stHorizontalBlock"] {{ align-items: center; gap: 10px; }}
.st-key-trhead {{ margin-top: 20px; }}
.sh2 .t {{ font-size: 24px; font-weight: 800; color: {t['head']}; display: flex; align-items: center; gap: 11px; }}
.sh2 .t svg {{ color: {t['primary']}; }} .sh2 .s {{ font-size: 14px; color: {t['muted']}; margin-top: 4px; }}
.st-key-prev button, .st-key-next button {{ display: flex; align-items: center; justify-content: center; width: 44px; height: 44px; min-height: 44px;
    padding: 0; border-radius: 50%; border: 1px solid {t['primary']}; background: {t['primary']}; }}
{_mask_rule('.st-key-prev button:before', 'left', '#fff')}
{_mask_rule('.st-key-next button:before', 'right', '#fff')}
.st-key-prev button:disabled, .st-key-next button:disabled {{ background: {t['card']}; border-color: {t['border']}; box-shadow: none; opacity: 1; }}
.st-key-prev button:disabled:before, .st-key-next button:disabled:before {{ background-color: {t['muted']}; opacity: .5; }}

/* ---------- movie cards ---------- */
.grid {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 22px; }}
.mc {{ position: relative; background: {t['card']}; border: 1px solid {t['border']}; border-radius: 18px; overflow: hidden; display: flex;
    flex-direction: column; box-shadow: 0 4px 16px {t['shadow']}; transition: transform .28s, box-shadow .28s, border-color .28s; }}
.mc:hover {{ transform: translateY(-6px); box-shadow: 0 18px 34px rgba(22,138,196,.16); border-color: #9CD2F0; }}
.mc .art {{ position: relative; height: 150px; background: {t['tile']}; display: flex; align-items: center; justify-content: center; }}
.mc .art:before {{ content: ""; position: absolute; inset: 10px; border: 1px dashed rgba(22,138,196,.22); border-radius: 12px; }}
.mc .fi {{ width: 58px; height: 58px; border-radius: 50%; background: {t['card']}; display: flex; align-items: center; justify-content: center;
    color: {t['primary']}; box-shadow: 0 6px 16px rgba(22,138,196,.18); transition: transform .28s; }}
.mc:hover .fi {{ transform: scale(1.06); }}
.badge {{ position: absolute; right: 12px; top: 12px; background: {t['card']}; color: {t['head']}; font-size: 13px; font-weight: 700; padding: 5px 9px;
    border-radius: 9px; display: flex; align-items: center; gap: 4px; box-shadow: 0 3px 10px {t['shadow']}; }}
.rank {{ position: absolute; left: 12px; top: 12px; background: {t['primary']}; color: #fff; font-size: 12.5px; font-weight: 700; padding: 5px 9px; border-radius: 9px; }}
.act {{ position: absolute; right: 12px; bottom: 12px; z-index: 3; background: {t['primary']}; color: #fff !important; font-size: 12.5px; font-weight: 700;
    padding: 7px 11px; border-radius: 9px; opacity: 0; transform: translateY(6px); transition: opacity .25s, transform .25s, background .25s; }}
.mc:hover .act {{ opacity: 1; transform: none; }} .act:hover {{ background: {t['hover']}; }}
.mc .bd {{ padding: 16px 18px 18px; display: flex; flex-direction: column; gap: 6px; flex: 1; }}
.mc .t {{ font-weight: 700; font-size: 16.5px; color: {t['head']}; line-height: 1.35; display: -webkit-box; -webkit-line-clamp: 2;
    -webkit-box-orient: vertical; overflow: hidden; min-height: 2.7em; }}
.mc .t {{ -webkit-line-clamp: 3; }}
.mc .m {{ font-size: 13.5px; color: {t['muted']}; }}
.mc .why {{ margin-top: auto; padding-top: 10px; border-top: 1px solid {t['border']}; font-size: 13px; color: {t['primary']}; font-weight: 600; line-height: 1.45; }}

/* featured selected movie (similar page) */
.feat {{ display: flex; gap: 28px; align-items: center; }}
.feat .ft {{ width: 150px; height: 150px; flex-shrink: 0; border-radius: 20px; background: {t['tile']}; display: flex; align-items: center; justify-content: center; }}
.feat .ft .fi {{ width: 70px; height: 70px; border-radius: 50%; background: {t['card']}; display: flex; align-items: center; justify-content: center;
    color: {t['primary']}; box-shadow: 0 6px 16px rgba(22,138,196,.18); }}
.feat .k {{ color: {t['primary']}; text-transform: uppercase; letter-spacing: 1.6px; font-size: 12.5px; font-weight: 700; }}
.feat .st {{ font-weight: 800; font-size: 30px; color: {t['head']}; letter-spacing: -.5px; margin: 4px 0 6px; line-height: 1.2; }}
.feat .m {{ font-size: 15px; color: {t['muted']}; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 9px; margin-top: 16px; }}
.chip {{ display: inline-flex; align-items: center; gap: 7px; background: {t['soft']}; border: 1px solid {t['border']}; border-radius: 10px;
    padding: 8px 13px; font-size: 13.5px; font-weight: 600; color: {t['head']}; }} .chip svg {{ color: {t['primary']}; }}

/* new user: picked movie above its slider */
.mini {{ display: flex; gap: 12px; align-items: center; min-height: 52px; }}
.mini .fi {{ width: 44px; height: 44px; border-radius: 12px; background: {t['tile']}; display: flex; align-items: center; justify-content: center;
    color: {t['primary']}; flex-shrink: 0; }}
.mini .mt {{ font-weight: 700; font-size: 15px; color: {t['head']}; line-height: 1.3; }} .mini .mm {{ font-size: 13px; color: {t['muted']}; }}

/* ---------- home: three sections ---------- */
.three {{ display: grid; grid-template-columns: 1fr 1.05fr 1fr; gap: 24px; margin-top: 16px; }}
.dn {{ display: flex; flex-direction: column; align-items: center; gap: 22px; }}
.dn svg path {{ transition: opacity .2s; }} .dn svg:hover path {{ opacity: .5; }} .dn svg path:hover {{ opacity: 1; }}
.legend {{ width: 100%; display: grid; grid-template-columns: 1fr 1fr; gap: 10px 22px; font-size: 14px; }}
.legend div {{ display: flex; align-items: center; gap: 10px; color: {t['text']}; }}
.legend i {{ width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }} .legend b {{ flex: 1; font-weight: 500; }} .legend span {{ color: {t['muted']}; }}
.sq {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
.sq > div {{ background: {t['soft']}; border: 1px solid {t['border']}; border-radius: 14px; padding: 18px 16px; transition: transform .25s, border-color .25s; }}
.sq > div:hover {{ transform: translateY(-3px); border-color: #9CD2F0; }}
.sq .c {{ width: 44px; height: 44px; border-radius: 12px; background: {t['card']}; display: flex; align-items: center; justify-content: center;
    color: {t['primary']}; margin-bottom: 12px; border: 1px solid {t['border']}; }}
.sq .n {{ font-size: 12px; font-weight: 800; color: {t['primary']}; letter-spacing: 1px; }}
.sq b {{ display: block; color: {t['head']}; font-size: 15px; margin: 3px 0; line-height: 1.3; }} .sq span {{ font-size: 13px; color: {t['muted']}; }}
.abt p {{ font-size: 15px; line-height: 1.75; margin-bottom: 18px !important; color: {t['text']}; }} .abt .chips {{ margin: 0 0 24px; }}

/* ---------- tables, group cards ---------- */
.tbl {{ width: 100%; border-collapse: separate; border-spacing: 0; font-size: 14.5px; }}
.tbl th {{ text-align: left; color: {t['muted']}; font-weight: 700; font-size: 12px; text-transform: uppercase; letter-spacing: .8px; padding: 13px 16px;
    background: {t['soft']}; border-bottom: 1px solid {t['border']}; }}
.tbl th:first-child {{ border-top-left-radius: 12px; }} .tbl th:last-child {{ border-top-right-radius: 12px; }}
.tbl td {{ padding: 13px 16px; color: {t['text']}; border-bottom: 1px solid {t['border']}; }}
.tbl tr:last-child td {{ border-bottom: none; }} .tbl tbody tr:hover td {{ background: {t['soft']}; }}
.tbl td.num, .tbl th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.tbl tr.hl td {{ background: {t['light']}; font-weight: 700; color: {t['head']}; }}
.groups {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 20px; }}
.gc {{ background: {t['card']}; border: 1px solid {t['border']}; border-top: 4px solid var(--c); border-radius: 18px; padding: 20px 22px;
    box-shadow: 0 4px 20px {t['shadow']}; transition: transform .25s; }} .gc:hover {{ transform: translateY(-3px); }}
.gc .gn {{ font-weight: 700; font-size: 16px; color: {t['head']}; }}
.gc .gu {{ font-size: 26px; font-weight: 800; color: {t['head']}; margin: 8px 0 2px; }} .gc .gu span {{ font-size: 14px; font-weight: 500; color: {t['muted']}; }}
.gc .gg {{ font-size: 13px; color: {t['muted']}; }}

/* ---------- footer ---------- */
.foot {{ margin: 24px -40px 0; padding: 30px 40px 34px; text-align: center; border-top: 1px solid {t['border']}; background: {t['card']}; }}
.foot .a {{ font-weight: 700; color: {t['head']}; font-size: 15px; }} .foot .a b {{ color: {t['primary']}; }}
.foot .b {{ color: {t['muted']}; font-size: 13px; margin-top: 6px; line-height: 1.6; }}

/* ---------- responsive ---------- */
@media (max-width: 1300px) {{
  .grid {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
  .hero img {{ width: 62%; }}
}}
@media (max-width: 1100px) {{
  .three {{ grid-template-columns: 1fr 1fr; }} .three .abt {{ grid-column: 1 / -1; }}
  .gl, .groups {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .gl.float {{ margin: -40px 20px 0; }}
  .grid {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
  .hero img {{ width: 70%; opacity: .55; }}
}}
@media (max-width: 760px) {{
  .block-container, [data-testid="stMainBlockContainer"] {{ padding: 22px 16px 0 !important; }}
  .hero {{ height: 320px; }} .hero .tx {{ left: 26px; }} .hn {{ font-size: 40px; }} .hero img {{ width: 100%; opacity: .3; }}
  .gl, .gl.float, .groups, .three {{ grid-template-columns: 1fr; }} .gl.float {{ margin: 16px 0 0; }}
  .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }} .mc .art {{ height: 110px; }}
  .feat {{ flex-direction: column; align-items: flex-start; }} .pgh .t {{ font-size: 28px; }}
  .foot {{ margin: 24px -16px 0; }}
}}
</style>"""


def logo():
    return """<div class="logo"><svg width="40" height="40" viewBox="0 0 40 40"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#38A9DF"/><stop offset="1" stop-color="#0E6FA3"/></linearGradient></defs>
<circle cx="20" cy="20" r="18" fill="none" stroke="url(#lg)" stroke-width="3.2"/><circle cx="20" cy="20" r="3.4" fill="url(#lg)"/>
<circle cx="20" cy="10.6" r="4.2" fill="none" stroke="url(#lg)" stroke-width="2.4"/><circle cx="20" cy="29.4" r="4.2" fill="none" stroke="url(#lg)" stroke-width="2.4"/>
<circle cx="10.6" cy="20" r="4.2" fill="none" stroke="url(#lg)" stroke-width="2.4"/><circle cx="29.4" cy="20" r="4.2" fill="none" stroke="url(#lg)" stroke-width="2.4"/></svg>
<div class="w">Cine<b>Match</b></div></div>"""


CTA = '<div class="cta"><div class="h">Your perfect movie awaits!</div><div class="p">Rate a few movies, get instant picks.</div></div>'


def page_header(ic, kicker, title, sub=""):
    return (f'<div class="pgh"><div class="pi">{icon(ic, 28)}</div><div><div class="k">{esc(kicker)}</div>'
            f'<div class="t">{esc(title)}</div><div class="s">{esc(sub)}</div></div></div>')


def section(title, note="", ic=None, small=False):
    i = icon(ic, 21) if ic else ""
    n = f'<div class="sn">{esc(note)}</div>' if note else ""
    return f'<div class="sec{" sm" if small else ""}"><div class="sh">{i}{esc(title)}</div>{n}</div>'


def note(text_html, ic="info"):
    return f'<div class="note">{icon(ic, 19)}<div>{text_html}</div></div>'


def formula(text_html):
    return f'<div class="formula">{icon("sigma", 19)}<div>{text_html}</div></div>'


def stats(items, float_=False):
    """items: (icon, value, label[, note])."""
    cells = []
    for it in items:
        ic, v, l = it[:3]
        n = f'<div class="n">{esc(it[3])}</div>' if len(it) > 3 and it[3] else ""
        sm = " sm" if len(str(v)) > 9 else ""
        cells.append(f'<div class="g"><div class="i">{icon(ic, 24)}</div><div><div class="v{sm}">{esc(v)}</div>'
                     f'<div class="l">{esc(l)}</div>{n}</div></div>')
    return f'<div class="gl{" float" if float_ else ""}">{"".join(cells)}</div>'


def hero():
    return (f'<div class="hero"><img src="app/static/hero_art.png" alt=""><div class="tx"><div class="hk">Welcome to</div>'
            f'<div class="hn">Cine<b>Match</b></div><a class="bt" href="top-movies" target="_self">Explore Movies {icon("arrow", 18)}</a></div></div>')


def trending_head():
    return (f'<div class="sh2"><div class="t">{icon("flame", 24)}Trending Movies</div>'
            f'<div class="s">Most rated in the last two years of the data (Sep 2016 - Sep 2018)</div></div>')


def movie_card(title, year, genres, rating="", why="", href="", rank=None):
    """Render one movie card with title, year, genres, rating, and reason."""
    g = " · ".join(str(genres).split("|")[:2])
    y = f"{esc(year)} · " if year not in (None, "") else ""
    b = f'<div class="badge">{icon("star", 13, "#F5B942", 1.5, "#F5B942")}{esc(rating)}</div>' if rating else ""
    r = f'<div class="rank">#{rank}</div>' if rank else ""
    a = f'<a class="act" href="{esc(href)}" target="_self">Similar →</a>' if href else ""
    w = f'<div class="why">{esc(why)}</div>' if why else ""
    return (f'<div class="mc"><div class="art"><div class="fi">{icon("clapper", 26)}</div>{r}{b}{a}</div>'
            f'<div class="bd"><div class="t" title="{esc(short_title(title))}">{esc(short_title(title))}</div>'
            f'<div class="m">{y}{esc(g)}</div>{w}</div></div>')


def featured(title, year, genres, chips):
    c = "".join(f'<span class="chip">{icon(i, 16)}{esc(t)}</span>' for i, t in chips)
    return (f'<div class="card"><div class="feat"><div class="ft"><div class="fi">{icon("clapper", 32)}</div></div><div>'
            f'<div class="k">Selected movie</div><div class="st">{esc(short_title(title))}</div>'
            f'<div class="m">{esc(year)} · {esc(str(genres).replace("|", " · "))}</div><div class="chips">{c}</div></div></div></div>')


def mini(title, year):
    return (f'<div class="mini"><div class="fi">{icon("clapper", 20)}</div><div><div class="mt">{esc(short_title(title))}</div>'
            f'<div class="mm">{esc(year)}</div></div></div>')


def table(df, num_cols=(), highlight=None):
    head = "".join(f'<th class="num">{esc(c)}</th>' if c in num_cols else f"<th>{esc(c)}</th>" for c in df.columns)
    rows = []
    for _, r in df.iterrows():
        cls = ' class="hl"' if highlight is not None and r.iloc[0] == highlight else ""
        cells = "".join(f'<td class="num">{esc(r[c])}</td>' if c in num_cols else f"<td>{esc(r[c])}</td>" for c in df.columns)
        rows.append(f"<tr{cls}>{cells}</tr>")
    return f'<table class="tbl"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def donut(values, labels, colors, size=180, hole=0.6):
    total = sum(values)
    r, ri, a0, out = size / 2, size / 2 * hole, -math.pi / 2, []
    for v, c, lab in zip(values, colors, labels):
        a1 = a0 + 2 * math.pi * v / total
        lg = 1 if a1 - a0 > math.pi else 0
        out.append(f'<path d="M {r+r*math.cos(a0):.1f} {r+r*math.sin(a0):.1f} A {r} {r} 0 {lg} 1 {r+r*math.cos(a1):.1f} {r+r*math.sin(a1):.1f} '
                   f'L {r+ri*math.cos(a1):.1f} {r+ri*math.sin(a1):.1f} A {ri} {ri} 0 {lg} 0 {r+ri*math.cos(a0):.1f} {r+ri*math.sin(a0):.1f} Z" '
                   f'fill="{c}" stroke="#fff" stroke-width="2.5"><title>{esc(lab)}: {v:,} genre labels ({v / total * 100:.0f}%)</title></path>')
        a0 = a1
    return f'<svg width="{size}" height="{size}" viewBox="-4 -4 {size+8} {size+8}">{"".join(out)}</svg>'


def three_sections(values, labels, pct, colors, n_movies, about):
    legend = "".join(f'<div><i style="background:{c}"></i><b>{esc(n)}</b><span>{p}%</span></div>' for n, p, c in zip(labels, pct, colors))
    steps = [("database", "Explore the data", "cleaning + EDA"), ("layers", "Smart recommendations", "4 methods"),
             ("sparkles", "Find your movies", "hybrid score"), ("clapper", "Enjoy the experience", "new users too")]
    sq = "".join(f'<div><div class="c">{icon(i, 22)}</div><div class="n">STEP {n+1}</div><b>{a}</b><span>{b}</span></div>'
                 for n, (i, a, b) in enumerate(steps))
    chips = "".join(f'<span class="chip">{icon(i, 16)}{t}</span>' for i, t in
                    [("trophy", "Popularity"), ("tag", "Content-based"), ("users", "Collaborative filtering"), ("grid", "Matrix factorization")])
    return (f'<div class="three">'
            f'<div class="card"><div class="ph"><div class="t"><span class="ib">{icon("pie", 20)}</span>Popular Genres</div>'
            f'<a class="lnk" href="explore-data" target="_self">View All {icon("arrow", 16)}</a></div>'
            f'<div class="dn">{donut(values, labels, colors)}<div class="legend">{legend}</div></div>'
            f'<div class="cap">Share of genre labels over all {n_movies:,} movies</div></div>'
            f'<div class="card"><div class="ph"><div class="t"><span class="ib">{icon("target", 20)}</span>How It Works</div></div><div class="sq">{sq}</div></div>'
            f'<div class="card abt"><div class="ph"><div class="t"><span class="ib">{icon("info", 20)}</span>About CineMatch</div></div>'
            f'<p>{esc(about)}</p><div class="chips">{chips}</div>'
            f'<a class="bt" href="evaluation" target="_self">See the results {icon("arrow", 18)}</a></div></div>')


def group_cards(items, colors):
    """items: (name, users, top genres text)."""
    return '<div class="groups">' + "".join(
        f'<div class="gc" style="--c:{colors[n]}"><div class="gn">{esc(name)}</div><div class="gu">{u} <span>users</span></div>'
        f'<div class="gg">{esc(g)}</div></div>' for n, (name, u, g) in enumerate(items)) + "</div>"


def footer():
    return ('<div class="foot"><div class="a">Cine<b>Match</b> · Hybrid Movie Recommendation System</div>'
            '<div class="b">Data Mining project · Dataset: MovieLens ml-latest-small, GroupLens Research, University of Minnesota</div></div>')
