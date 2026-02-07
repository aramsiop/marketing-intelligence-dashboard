"""
Market Intelligence Dashboard
Premium Streamlit interface — brand vibe analysis, TikTok script generation,
tone scanning, and PDF/Markdown export.
"""

import io
import os
import textwrap
from datetime import datetime

import streamlit as st
import plotly.graph_objects as go
import matplotlib
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from fpdf import FPDF

FONTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")

matplotlib.use("Agg")

from vibe_analyzer import analyze_brand, VIBE_PROFILES
from content_generator import generate_scripts_offline, generate_scripts_ai
from tone_scanner import scan_scripts

# ── Page Config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Market Intelligence Dashboard",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Premium CSS ──────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@200;300;400;500;600;700&family=JetBrains+Mono:wght@300;400&display=swap');

:root {
    --gold: #d4d4d8;
    --gold-light: #e8e8ec;
    --gold-dark: #8a8a90;
    --bg-primary: #08080a;
    --bg-card: #0e0e12;
    --bg-card-hover: #141418;
    --border: #1e1e24;
    --border-hover: #2e2e36;
    --text-primary: #e8e8ec;
    --text-secondary: #7a7a86;
    --text-muted: #4a4a54;
    --accent-red: #e04040;
    --accent-green: #40c070;
    --accent-blue: #4080e0;
}

/* ── Global ── */
.stApp {
    background-color: var(--bg-primary);
    color: var(--text-primary);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

section[data-testid="stSidebar"] {
    background-color: #0a0a0e;
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown li {
    font-size: 0.88rem;
    color: var(--text-secondary);
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Inter', sans-serif !important;
    font-weight: 300 !important;
    letter-spacing: -0.01em;
    color: var(--text-primary) !important;
}

hr {
    border-color: var(--border) !important;
    margin: 2rem 0 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: #2a2a32; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #3a3a42; }

/* ── Masthead ── */
.masthead {
    padding: 2.5rem 0 1.5rem 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 2.5rem;
}
.masthead-title {
    font-size: 2rem;
    font-weight: 200;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: #fff;
    margin: 0;
    line-height: 1.2;
}
.masthead-sub {
    font-size: 0.7rem;
    letter-spacing: 0.4em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-top: 0.6rem;
}

/* ── Section Labels ── */
.section-label {
    font-size: 0.65rem;
    font-weight: 500;
    letter-spacing: 0.35em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--border);
}

/* ── Cards ── */
.card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1.8rem;
    margin-bottom: 1rem;
    transition: border-color 0.3s ease, background 0.3s ease;
}
.card:hover {
    border-color: var(--border-hover);
    background: var(--bg-card-hover);
}

/* ── Metric Cards ── */
.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1.5rem;
    text-align: center;
}
.metric-value {
    font-size: 1.8rem;
    font-weight: 600;
    color: var(--gold);
    line-height: 1.2;
    font-family: 'Inter', sans-serif;
}
.metric-value-white {
    font-size: 1.5rem;
    font-weight: 500;
    color: #fff;
    line-height: 1.2;
}
.metric-label {
    font-size: 0.6rem;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 0.5rem;
}
.metric-sub {
    font-size: 0.75rem;
    color: var(--text-secondary);
    margin-top: 0.3rem;
}

/* ── Script Cards ── */
.script-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-left: 2px solid var(--gold);
    border-radius: 0 8px 8px 0;
    padding: 2rem;
    margin-bottom: 1.5rem;
}
.script-number {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    color: var(--gold-dark);
    text-transform: uppercase;
    margin-bottom: 0.8rem;
}
.script-hook {
    font-size: 1.25rem;
    font-weight: 500;
    color: #fff;
    line-height: 1.45;
    margin-bottom: 1.2rem;
}
.script-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: var(--gold);
    margin-top: 1.2rem;
    margin-bottom: 0.4rem;
}
.script-text {
    color: var(--text-secondary);
    line-height: 1.75;
    font-size: 0.9rem;
}
.script-notes {
    color: var(--text-muted);
    line-height: 1.6;
    font-size: 0.85rem;
    font-style: italic;
}

/* ── Tone Scanner ── */
.grade-badge {
    display: inline-block;
    font-size: 2.5rem;
    font-weight: 700;
    font-family: 'Inter', sans-serif;
    width: 72px;
    height: 72px;
    line-height: 72px;
    text-align: center;
    border-radius: 8px;
    border: 2px solid var(--gold);
    color: var(--gold);
}
.tone-bar-container {
    background: #141418;
    border-radius: 4px;
    height: 8px;
    width: 100%;
    margin: 4px 0 8px 0;
    overflow: hidden;
}
.tone-bar-fill {
    height: 100%;
    border-radius: 4px;
    transition: width 0.6s ease;
}
.recommendation-item {
    background: #0e0e14;
    border: 1px solid var(--border);
    border-left: 2px solid var(--accent-blue);
    border-radius: 0 6px 6px 0;
    padding: 0.8rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.85rem;
    color: var(--text-secondary);
    line-height: 1.5;
}

/* ── Palette ── */
.palette-swatch {
    display: inline-flex;
    align-items: center;
    margin-right: 1rem;
    margin-bottom: 0.5rem;
}
.palette-dot {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    border: 1px solid #2a2a32;
    margin-right: 8px;
    display: inline-block;
}
.palette-hex {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--text-muted);
}

/* ── Buttons ── */
.stButton > button {
    background: var(--gold);
    color: #000;
    border: none;
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    font-size: 0.72rem;
    padding: 0.7rem 2rem;
    border-radius: 4px;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    background: var(--gold-light);
    transform: translateY(-1px);
    box-shadow: 0 4px 16px rgba(201,169,110,0.2);
}
.stDownloadButton > button {
    background: transparent;
    color: var(--gold);
    border: 1px solid var(--gold-dark);
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    font-size: 0.7rem;
    padding: 0.6rem 1.5rem;
    border-radius: 4px;
    transition: all 0.2s ease;
}
.stDownloadButton > button:hover {
    background: var(--gold);
    color: #000;
    border-color: var(--gold);
}

/* ── Inputs ── */
.stTextInput input, .stTextArea textarea {
    background-color: #0e0e12 !important;
    border: 1px solid var(--border) !important;
    color: var(--text-primary) !important;
    border-radius: 4px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.88rem !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--gold-dark) !important;
    box-shadow: 0 0 0 1px var(--gold-dark) !important;
}

/* ── Expanders ── */
div[data-testid="stExpander"] {
    border: 1px solid var(--border);
    border-radius: 6px;
    background: var(--bg-card);
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    border-bottom: 1px solid var(--border);
}
.stTabs [data-baseweb="tab"] {
    font-family: 'Inter', sans-serif;
    font-size: 0.75rem;
    font-weight: 500;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--text-muted);
    padding: 0.8rem 1.5rem;
    border: none;
    background: transparent;
}
.stTabs [aria-selected="true"] {
    color: var(--gold) !important;
    border-bottom: 2px solid var(--gold) !important;
    background: transparent !important;
}

/* ── Landing Step Cards ── */
.step-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 2rem;
    min-height: 200px;
    transition: border-color 0.3s ease;
}
.step-card:hover {
    border-color: var(--border-hover);
}
.step-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem;
    letter-spacing: 0.3em;
    color: var(--gold-dark);
    text-transform: uppercase;
    margin-bottom: 0.8rem;
}
.step-title {
    font-size: 1.1rem;
    font-weight: 400;
    color: #fff;
    margin-bottom: 0.8rem;
}
.step-desc {
    font-size: 0.82rem;
    color: var(--text-secondary);
    line-height: 1.65;
}

/* ── Footer ── */
.footer {
    text-align: center;
    padding: 3rem 0 2rem 0;
    border-top: 1px solid var(--border);
    margin-top: 3rem;
}
.footer-text {
    font-size: 0.6rem;
    letter-spacing: 0.4em;
    text-transform: uppercase;
    color: var(--text-muted);
}
</style>
""", unsafe_allow_html=True)

# ── Chart Builders ───────────────────────────────────────────────────────────


def create_radar_chart(rankings: list) -> go.Figure:
    vibes = [r[0] for r in rankings]
    scores = [r[1] for r in rankings]
    fig = go.Figure()

    max_val = max(scores) * 1.15 if scores else 1

    # Outer boundary
    fig.add_trace(go.Scatterpolar(
        r=[max_val] * len(vibes) + [max_val],
        theta=vibes + [vibes[0]],
        fill="toself",
        fillcolor="rgba(22,22,24,0.4)",
        line=dict(color="rgba(40,40,44,0.3)", width=1),
        hoverinfo="skip", showlegend=False,
    ))

    # Data trace — clean white on black
    fig.add_trace(go.Scatterpolar(
        r=scores + [scores[0]],
        theta=vibes + [vibes[0]],
        fill="toself",
        fillcolor="rgba(212,212,216,0.06)",
        line=dict(color="#d4d4d8", width=2),
        marker=dict(size=6, color="#e0e0e0", line=dict(color="#0a0a0a", width=2)),
        hovertemplate="%{theta}: %{r:.1f}%<extra></extra>",
        showlegend=False,
    ))

    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                visible=True, range=[0, max_val],
                gridcolor="rgba(40,40,44,0.4)", gridwidth=1,
                tickfont=dict(size=9, color="#3a3a3e", family="JetBrains Mono"),
                ticksuffix="%",
            ),
            angularaxis=dict(
                gridcolor="rgba(40,40,44,0.25)", gridwidth=1,
                tickfont=dict(size=11, color="#8a8a90", family="Inter"),
            ),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=70, r=70, t=50, b=50),
        height=420,
    )
    return fig


def create_bar_chart(rankings: list) -> go.Figure:
    vibes = [r[0] for r in reversed(rankings)]
    scores = [r[1] for r in reversed(rankings)]
    max_score = max(scores) if scores else 1

    # Monochrome gradient — top score is white, rest fade to dark slate
    colors = ["#d4d4d8" if s == max_score else "#28282c" for s in scores]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=vibes, x=scores, orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{s:.1f}%" for s in scores],
        textposition="outside",
        textfont=dict(color="#5a5a60", size=10, family="JetBrains Mono"),
        hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            showgrid=True, gridcolor="rgba(40,40,44,0.2)", gridwidth=1,
            zeroline=False, tickfont=dict(color="#3a3a3e", size=9, family="JetBrains Mono"),
            range=[0, max_score * 1.3],
        ),
        yaxis=dict(tickfont=dict(color="#a0a0a6", size=11, family="Inter")),
        margin=dict(l=140, r=80, t=20, b=30),
        height=380, bargap=0.35,
    )
    return fig


def create_vibe_donut(rankings: list) -> go.Figure:
    """Donut chart — monochrome grey scale, lightest = dominant vibe."""
    vibes = [r[0] for r in rankings if r[1] > 0]
    scores = [r[1] for r in rankings if r[1] > 0]

    mono_scale = ["#d4d4d8", "#a0a0a6", "#707076", "#505056", "#3a3a3e", "#2a2a2e", "#1e1e22", "#161618"]

    fig = go.Figure(go.Pie(
        labels=vibes, values=scores,
        hole=0.65,
        marker=dict(
            colors=mono_scale[:len(vibes)],
            line=dict(color="#0a0a0a", width=2),
        ),
        textinfo="label",
        textfont=dict(size=10, color="#8a8a90", family="Inter"),
        hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
        sort=False,
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(l=20, r=20, t=20, b=20),
        height=320,
        annotations=[dict(
            text="VIBE<br>MIX",
            x=0.5, y=0.5, font_size=12, font_color="#3a3a3e",
            font_family="Inter", showarrow=False,
        )],
    )
    return fig


def create_tone_gauge(score: float, title: str, color: str) -> go.Figure:
    """Gauge chart — matte monochrome."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number=dict(font=dict(size=36, color="#d4d4d8", family="Inter"), suffix=""),
        gauge=dict(
            axis=dict(range=[0, 100], tickwidth=0, tickcolor="rgba(0,0,0,0)",
                      tickfont=dict(size=8, color="#3a3a3e")),
            bar=dict(color="#d4d4d8", thickness=0.3),
            bgcolor="rgba(22,22,24,0.8)",
            borderwidth=0,
            steps=[
                dict(range=[0, 35], color="rgba(22,22,24,0.5)"),
                dict(range=[35, 65], color="rgba(30,30,34,0.5)"),
                dict(range=[65, 100], color="rgba(42,42,46,0.5)"),
            ],
            threshold=dict(line=dict(color="#e0e0e0", width=2), thickness=0.8, value=score),
        ),
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=200,
        margin=dict(l=30, r=30, t=50, b=10),
        annotations=[dict(
            text=title, x=0.5, y=0.25,
            font=dict(size=10, color="#5a5a60", family="Inter"),
            showarrow=False, xref="paper", yref="paper",
        )],
    )
    return fig


def create_wordcloud_figure(keyword_matches: dict):
    """Word cloud — monochrome whites and greys on black."""
    all_words = []
    for words in keyword_matches.values():
        all_words.extend(words)

    if not all_words:
        fig, ax = plt.subplots(figsize=(10, 4), facecolor="#08080a")
        ax.text(0.5, 0.5, "Provide more brand copy for keyword analysis",
                ha="center", va="center", color="#3a3a44", fontsize=13,
                fontfamily="sans-serif", fontstyle="italic")
        ax.set_facecolor("#08080a")
        ax.axis("off")
        return fig

    freq = {}
    for w in all_words:
        freq[w] = freq.get(w, 0) + 1

    mono_palette = ["#e0e0e4", "#c8c8cc", "#a8a8ae", "#909096", "#78787e",
                    "#d0d0d4", "#b8b8bc", "#686870"]

    def mono_color_func(*args, **kwargs):
        import random as _r
        return _r.choice(mono_palette)

    wc = WordCloud(
        width=1200, height=500,
        background_color="#08080a",
        color_func=mono_color_func,
        max_words=60, prefer_horizontal=0.8,
        min_font_size=11, max_font_size=80,
        relative_scaling=0.5,
    ).generate_from_frequencies(freq)

    fig, ax = plt.subplots(figsize=(10, 4.2), facecolor="#08080a")
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    return fig


# ── PDF Generator ────────────────────────────────────────────────────────────


def _sanitize_pdf_text(text: str) -> str:
    """Replace Unicode characters that may not render in standard PDF fonts."""
    replacements = {
        "\u2013": "-",   # en-dash
        "\u2014": "-",   # em-dash
        "\u2015": "-",   # horizontal bar
        "\u2018": "'",   # left single quote
        "\u2019": "'",   # right single quote
        "\u201c": '"',   # left double quote
        "\u201d": '"',   # right double quote
        "\u2026": "...", # ellipsis
        "\u2022": "-",   # bullet
        "\u00a0": " ",   # non-breaking space
        "\u200b": "",    # zero-width space
        "\u200e": "",    # left-to-right mark
        "\u200f": "",    # right-to-left mark
        "\u2032": "'",   # prime
        "\u2033": '"',   # double prime
        "\u2039": "<",   # single left angle quote
        "\u203a": ">",   # single right angle quote
        "\u00ab": "<<",  # left guillemet
        "\u00bb": ">>",  # right guillemet
        "\u2010": "-",   # hyphen
        "\u2011": "-",   # non-breaking hyphen
        "\u2012": "-",   # figure dash
        "\ufeff": "",    # BOM
        "\u00ad": "",    # soft hyphen
    }
    for char, repl in replacements.items():
        text = text.replace(char, repl)
    return text


def _setup_pdf_fonts(pdf: FPDF) -> str:
    """Register DejaVuSans if available, return the font family name to use."""
    ttf_path = os.path.join(FONTS_DIR, "DejaVuSans.ttf")
    ttf_bold = os.path.join(FONTS_DIR, "DejaVuSans-Bold.ttf")
    ttf_italic = os.path.join(FONTS_DIR, "DejaVuSans-Oblique.ttf")
    ttf_bi = os.path.join(FONTS_DIR, "DejaVuSans-BoldOblique.ttf")

    if os.path.isfile(ttf_path):
        pdf.add_font("DejaVu", "", ttf_path, uni=True)
        if os.path.isfile(ttf_bold):
            pdf.add_font("DejaVu", "B", ttf_bold, uni=True)
        if os.path.isfile(ttf_italic):
            pdf.add_font("DejaVu", "I", ttf_italic, uni=True)
        if os.path.isfile(ttf_bi):
            pdf.add_font("DejaVu", "BI", ttf_bi, uni=True)
        return "DejaVu"
    return "Helvetica"


def generate_pdf(results: dict, scripts: list, tone_data: dict) -> bytes:
    """Generate a clean, professional PDF report."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)

    font = _setup_pdf_fonts(pdf)
    s = _sanitize_pdf_text  # shorthand

    # ── Cover Page ──
    pdf.add_page()
    pdf.set_fill_color(8, 8, 10)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_font(font, "", 10)
    pdf.set_text_color(120, 120, 130)
    pdf.set_y(40)
    pdf.cell(0, 8, "MARKET INTELLIGENCE REPORT", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(font, "B", 28)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 20, s(results["brand_name"].upper()), align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(font, "", 10)
    pdf.set_text_color(201, 169, 110)
    pdf.cell(0, 8, s(f"Primary Vibe: {results['primary_vibe']}  |  Secondary: {results['secondary_vibe'] or 'N/A'}"),
             align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font(font, "", 8)
    pdf.set_text_color(80, 80, 90)
    pdf.set_y(260)
    pdf.cell(0, 6, s(f"Generated {datetime.now().strftime('%B %d, %Y at %H:%M')}"),
             align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, "Market Intelligence Dashboard", align="C", new_x="LMARGIN", new_y="NEXT")

    # ── Vibe Analysis Page ──
    pdf.add_page()
    pdf.set_fill_color(8, 8, 10)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_font(font, "B", 14)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 10, "VIBE ANALYSIS", new_x="LMARGIN", new_y="NEXT")

    pdf.set_draw_color(30, 30, 36)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(8)

    # Profile
    profile = results["vibe_profile"]
    pdf.set_font(font, "", 9)
    pdf.set_text_color(200, 200, 210)
    pdf.multi_cell(0, 5, s(profile["description"]))
    pdf.ln(3)
    pdf.set_text_color(201, 169, 110)
    pdf.set_font(font, "I", 9)
    pdf.cell(0, 6, s(f'Tone: "{profile["tone"]}"'), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # Rankings table
    pdf.set_font(font, "B", 10)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "VIBE RANKINGS", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    for vibe, score in results["rankings"]:
        pdf.set_font(font, "", 9)
        pdf.set_text_color(180, 180, 190)
        pdf.cell(60, 6, s(vibe))

        # Draw bar
        bar_width = score * 0.8
        pdf.set_fill_color(201, 169, 110) if score == results["rankings"][0][1] else pdf.set_fill_color(42, 42, 50)
        pdf.rect(pdf.get_x(), pdf.get_y() + 1, bar_width, 4, "F")

        pdf.set_text_color(120, 120, 130)
        pdf.set_font(font, "", 8)
        pdf.cell(0, 6, f"  {score:.1f}%", new_x="LMARGIN", new_y="NEXT")

    # Sentiment & stats
    pdf.ln(8)
    pdf.set_font(font, "B", 10)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "METRICS", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(font, "", 9)
    pdf.set_text_color(180, 180, 190)

    analysis = results["analysis"]
    pdf.cell(0, 6, s(f"Sentiment: {analysis['sentiment']:+.3f}  |  Subjectivity: {analysis['subjectivity']:.3f}  |  Words Analyzed: {analysis['word_count']}"),
             new_x="LMARGIN", new_y="NEXT")

    # ── Tone Scan Page ──
    if tone_data:
        pdf.add_page()
        pdf.set_fill_color(8, 8, 10)
        pdf.rect(0, 0, 210, 297, "F")

        agg = tone_data["aggregate"]

        pdf.set_font(font, "B", 14)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 10, "TONE SCAN RESULTS", new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(30, 30, 36)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(8)

        pdf.set_font(font, "B", 20)
        pdf.set_text_color(201, 169, 110)
        pdf.cell(0, 12, s(f"Grade: {agg['grade']}  |  Score: {agg['combined_score']}/100"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(font, "I", 9)
        pdf.set_text_color(140, 140, 150)
        pdf.cell(0, 6, s(agg["grade_label"]), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)

        pdf.set_font(font, "", 9)
        pdf.set_text_color(180, 180, 190)
        pdf.cell(0, 6, s(f"Avant-Garde Score: {agg['avant_garde_score']}/100    |    Exclusivity Score: {agg['exclusivity_score']}/100"),
                 new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)

        if agg["recommendations"]:
            pdf.set_font(font, "B", 10)
            pdf.set_text_color(255, 255, 255)
            pdf.cell(0, 8, "RECOMMENDATIONS", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
            pdf.set_font(font, "", 8)
            pdf.set_text_color(160, 160, 170)
            for rec in agg["recommendations"]:
                pdf.multi_cell(0, 4.5, s(f"  {rec}"))
                pdf.ln(2)

    # ── Scripts Pages ──
    pdf.add_page()
    pdf.set_fill_color(8, 8, 10)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_font(font, "B", 14)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 10, "TIKTOK SCRIPTS", new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(30, 30, 36)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)

    for i, script in enumerate(scripts):
        if pdf.get_y() > 220:
            pdf.add_page()
            pdf.set_fill_color(8, 8, 10)
            pdf.rect(0, 0, 210, 297, "F")

        pdf.set_font(font, "B", 10)
        pdf.set_text_color(201, 169, 110)
        pdf.cell(0, 7, f"SCRIPT {i+1}", new_x="LMARGIN", new_y="NEXT")

        pdf.set_font(font, "B", 11)
        pdf.set_text_color(255, 255, 255)
        pdf.multi_cell(0, 6, s(script.get("hook", "")))
        pdf.ln(2)

        for label, key in [("DIRECTION", "body"), ("CTA", "cta"), ("PRODUCTION", "style_notes")]:
            pdf.set_font(font, "B", 7)
            pdf.set_text_color(120, 120, 130)
            pdf.cell(0, 5, label, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font(font, "", 8)
            pdf.set_text_color(170, 170, 180)
            pdf.multi_cell(0, 4.5, s(script.get(key, "")))
            pdf.ln(1)

        pdf.set_draw_color(30, 30, 36)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(6)

    return pdf.output()


# ── Markdown Generator ───────────────────────────────────────────────────────


def generate_markdown(results: dict, scripts: list, tone_data: dict) -> str:
    """Generate a clean Markdown report."""
    ts = datetime.now().strftime("%B %d, %Y at %H:%M")
    profile = results["vibe_profile"]
    analysis = results["analysis"]

    md = f"""# Market Intelligence Report: {results['brand_name']}

> Generated {ts}

---

## Vibe Analysis

| Metric | Value |
|--------|-------|
| **Primary Vibe** | {results['primary_vibe']} |
| **Secondary Vibe** | {results['secondary_vibe'] or 'N/A'} |
| **Sentiment** | {analysis['sentiment']:+.3f} |
| **Subjectivity** | {analysis['subjectivity']:.3f} |
| **Words Analyzed** | {analysis['word_count']} |

### Profile

{profile['description']}

> *"{profile['tone']}"*

### Vibe Rankings

| Vibe | Score |
|------|-------|
"""
    for vibe, score in results["rankings"]:
        bar = "█" * int(score / 3) + "░" * (33 - int(score / 3))
        md += f"| {vibe} | `{bar}` {score:.1f}% |\n"

    # Matched Keywords
    md += "\n### Matched Keywords\n\n"
    for vibe, keywords in analysis["keyword_matches"].items():
        if keywords:
            md += f"- **{vibe}**: {', '.join(f'`{k}`' for k in keywords)}\n"

    # Tone Scan
    if tone_data:
        agg = tone_data["aggregate"]
        md += f"""
---

## Tone Scan: Avant-Garde & Exclusivity

| Metric | Score |
|--------|-------|
| **Combined Grade** | **{agg['grade']}** — {agg['grade_label']} |
| **Combined Score** | {agg['combined_score']}/100 |
| **Avant-Garde Score** | {agg['avant_garde_score']}/100 |
| **Exclusivity Score** | {agg['exclusivity_score']}/100 |

### Detected Keywords

- **Avant-Garde**: {', '.join(f'`{k}`' for k in agg['matched_ag_keywords']) or 'None detected'}
- **Exclusivity**: {', '.join(f'`{k}`' for k in agg['matched_ex_keywords']) or 'None detected'}

### Recommendations

"""
        for rec in agg["recommendations"]:
            md += f"- {rec}\n"

    # Scripts
    md += "\n---\n\n## TikTok Scripts\n\n"
    for i, s in enumerate(scripts):
        md += f"""### Script {i+1}

**Hook:** {s.get('hook', '')}

**Direction:** {s.get('body', '')}

**CTA:** {s.get('cta', '')}

**Production Notes:** *{s.get('style_notes', '')}*

---

"""

    md += f"\n*Market Intelligence Dashboard — {ts}*\n"
    return md


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("""
    <div style="padding: 1rem 0; border-bottom: 1px solid #1e1e24; margin-bottom: 1.5rem;">
        <p style="font-size: 0.55rem; letter-spacing: 0.4em; text-transform: uppercase;
                  color: #4a4a54; margin-bottom: 0.4rem;">Intelligence Suite</p>
        <p style="font-size: 1.1rem; font-weight: 300; color: #fff; letter-spacing: 0.1em;">
            MKT / INTEL</p>
    </div>
    """, unsafe_allow_html=True)

    brand_name = st.text_input("Brand Name", placeholder="e.g. Aesop, Off-White, Loro Piana")
    brand_url = st.text_input("Website URL (optional)", placeholder="https://www.brand.com")
    brand_text = st.text_area("Brand Copy (optional)",
        placeholder="Paste mission statements, taglines, about page text, ad copy...",
        height=110)

    st.markdown('<div style="border-top: 1px solid #1e1e24; margin: 1.2rem 0;"></div>', unsafe_allow_html=True)

    use_ai = st.toggle("OpenAI Script Generation", value=False)
    api_key = ""
    if use_ai:
        api_key = st.text_input("API Key", type="password", placeholder="sk-...")

    st.markdown('<div style="border-top: 1px solid #1e1e24; margin: 1.2rem 0;"></div>', unsafe_allow_html=True)

    num_scripts = st.slider("Scripts to Generate", 1, 5, 5)
    custom_direction = st.text_area("Creative Direction (optional)",
        placeholder="e.g. Gen Z audience, Y2K aesthetic, sustainability angle...", height=70)

    st.markdown('<div style="border-top: 1px solid #1e1e24; margin: 1.2rem 0;"></div>', unsafe_allow_html=True)
    analyze_btn = st.button("ANALYZE & GENERATE", use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN CONTENT
# ══════════════════════════════════════════════════════════════════════════════

# Masthead
st.markdown("""
<div class="masthead">
    <p class="masthead-title">Market Intelligence</p>
    <p class="masthead-sub">Brand Vibe Analysis &ensp;/&ensp; Content Generation &ensp;/&ensp; Tone Scanning</p>
</div>
""", unsafe_allow_html=True)


# ── Landing State ────────────────────────────────────────────────────────────

if not analyze_btn and "results" not in st.session_state:

    col1, col2, col3 = st.columns(3, gap="medium")
    with col1:
        st.markdown("""
        <div class="step-card">
            <p class="step-num">01 / Analyze</p>
            <p class="step-title">Brand Vibe Analysis</p>
            <p class="step-desc">NLP-powered classification across 8 aesthetic archetypes.
            Feed in a URL, brand copy, or both — the engine extracts vibe signals
            and maps the brand's aesthetic DNA.</p>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="step-card">
            <p class="step-num">02 / Generate</p>
            <p class="step-title">TikTok Script Engine</p>
            <p class="step-desc">Production-ready scripts matched to the detected vibe.
            Each script includes hooks, shot-by-shot direction, CTAs, and
            production notes for immediate creative handoff.</p>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="step-card">
            <p class="step-num">03 / Scan & Export</p>
            <p class="step-title">Tone Scanner + Reports</p>
            <p class="step-desc">Deep linguistic scan of generated copy for avant-garde
            and exclusivity tone markers. Export as PDF or Markdown for
            management presentations and creative briefs.</p>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<p class="section-label">Vibe Taxonomy</p>', unsafe_allow_html=True)

    cols = st.columns(4, gap="small")
    for i, (vibe, profile) in enumerate(VIBE_PROFILES.items()):
        with cols[i % 4]:
            palette_html = "".join(
                f'<span style="display:inline-block;width:14px;height:14px;border-radius:50%;'
                f'background:{c};margin-right:3px;border:1px solid #2a2a32;"></span>'
                for c in profile["color_palette"]
            )
            st.markdown(f"""
            <div class="card" style="min-height: 190px;">
                <p style="font-size: 0.95rem; font-weight: 500; color: #fff;
                          margin-bottom: 0.5rem;">{vibe}</p>
                <p style="font-size: 0.78rem; color: #7a7a86; line-height: 1.55;
                          margin-bottom: 0.6rem;">{profile['description']}</p>
                <div style="margin-bottom: 0.4rem;">{palette_html}</div>
                <p style="font-size: 0.7rem; color: #a0a0a6; font-style: italic;">
                    "{profile['tone']}"</p>
            </div>""", unsafe_allow_html=True)

else:
    # ══════════════════════════════════════════════════════════════════════
    # ANALYSIS RESULTS
    # ══════════════════════════════════════════════════════════════════════

    if analyze_btn:
        if not brand_name:
            st.error("Enter a brand name in the sidebar to begin.")
            st.stop()

        with st.spinner("Analyzing brand DNA..."):
            results = analyze_brand(
                brand_name=brand_name,
                url=brand_url if brand_url else None,
                custom_text=brand_text if brand_text else None,
            )

        with st.spinner("Generating scripts..."):
            if use_ai and api_key:
                scripts = generate_scripts_ai(
                    primary_vibe=results["primary_vibe"],
                    secondary_vibe=results["secondary_vibe"],
                    brand_name=brand_name, api_key=api_key,
                    num_scripts=num_scripts, custom_direction=custom_direction,
                )
            else:
                scripts = generate_scripts_offline(
                    primary_vibe=results["primary_vibe"],
                    secondary_vibe=results["secondary_vibe"],
                    brand_name=brand_name, num_scripts=num_scripts,
                )

        with st.spinner("Scanning tone..."):
            tone_data = scan_scripts(scripts)

        st.session_state["results"] = results
        st.session_state["scripts"] = scripts
        st.session_state["tone_data"] = tone_data

    results = st.session_state["results"]
    scripts = st.session_state["scripts"]
    tone_data = st.session_state.get("tone_data")

    # ── Top Metrics ──────────────────────────────────────────────────────

    m1, m2, m3, m4 = st.columns(4, gap="small")

    with m1:
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Primary Vibe</p>
            <p class="metric-value-white">{results['primary_vibe']}</p>
        </div>""", unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Secondary Vibe</p>
            <p class="metric-value-white" style="color: #7a7a86;">{results['secondary_vibe'] or 'N/A'}</p>
        </div>""", unsafe_allow_html=True)
    with m3:
        sent = results["analysis"]["sentiment"]
        sent_label = "Positive" if sent > 0.1 else "Neutral" if sent > -0.1 else "Negative"
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Sentiment</p>
            <p class="metric-value">{sent:+.2f}</p>
            <p class="metric-sub">{sent_label}</p>
        </div>""", unsafe_allow_html=True)
    with m4:
        top_score = results["rankings"][0][1] if results["rankings"] else 0
        st.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Confidence</p>
            <p class="metric-value">{top_score:.1f}%</p>
            <p class="metric-sub">Top archetype match</p>
        </div>""", unsafe_allow_html=True)

    # ── Tabbed Sections ──────────────────────────────────────────────────

    tab_vibe, tab_scripts, tab_tone, tab_export = st.tabs([
        "Vibe Breakdown", "TikTok Scripts", "Tone Scanner", "Export"
    ])

    # ── TAB: Vibe Breakdown ──────────────────────────────────────────────

    with tab_vibe:
        st.markdown('<p class="section-label">Vibe Profile</p>', unsafe_allow_html=True)
        profile = results["vibe_profile"]

        p1, p2 = st.columns([2, 1], gap="medium")
        with p1:
            st.markdown(f"""
            <div class="card">
                <p style="color: #c8c8d0; font-size: 0.95rem; line-height: 1.75;">
                    {profile['description']}</p>
                <p style="color: var(--gold); font-size: 0.85rem; margin-top: 1.2rem;
                          font-style: italic; border-top: 1px solid #1e1e24; padding-top: 1rem;">
                    "{profile['tone']}"</p>
            </div>""", unsafe_allow_html=True)
        with p2:
            palette_html = "".join(
                f'<div class="palette-swatch"><span class="palette-dot" style="background:{c};"></span>'
                f'<span class="palette-hex">{c}</span></div>'
                for c in profile["color_palette"]
            )
            st.markdown(f"""
            <div class="card">
                <p class="metric-label" style="margin-bottom: 1rem;">Color Palette</p>
                {palette_html}
            </div>""", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown('<p class="section-label">Vibe Distribution</p>', unsafe_allow_html=True)

        c1, c2 = st.columns(2, gap="medium")
        with c1:
            st.plotly_chart(create_radar_chart(results["rankings"]), use_container_width=True, key="radar_v2")
        with c2:
            st.plotly_chart(create_bar_chart(results["rankings"]), use_container_width=True, key="bar_v2")

        # Donut
        d1, d2 = st.columns([1, 2], gap="medium")
        with d1:
            st.plotly_chart(create_vibe_donut(results["rankings"]), use_container_width=True, key="donut")
        with d2:
            st.markdown('<p class="section-label">Keyword Signal Cloud</p>', unsafe_allow_html=True)
            wc_fig = create_wordcloud_figure(results["analysis"]["keyword_matches"])
            st.pyplot(wc_fig, use_container_width=True)
            plt.close(wc_fig)

        # Keyword detail
        with st.expander("Matched Keywords by Vibe"):
            kw_cols = st.columns(3)
            idx = 0
            for vibe, keywords in results["analysis"]["keyword_matches"].items():
                if keywords:
                    with kw_cols[idx % 3]:
                        st.markdown(f"**{vibe}**")
                        st.markdown(", ".join(f"`{k}`" for k in keywords))
                    idx += 1

    # ── TAB: TikTok Scripts ──────────────────────────────────────────────

    with tab_scripts:
        st.markdown(f'<p class="section-label">{len(scripts)} Scripts &ensp;/&ensp; {results["primary_vibe"]} Vibe &ensp;/&ensp; {results["brand_name"]}</p>',
                    unsafe_allow_html=True)

        for i, script in enumerate(scripts):
            # Per-script tone badge if available
            tone_badge = ""
            if tone_data and i < len(tone_data.get("per_script", [])):
                ps = tone_data["per_script"][i]
                tone_badge = (
                    f'<span style="float:right; font-family: JetBrains Mono, monospace; '
                    f'font-size: 0.65rem; color: #a0a0a6; border: 1px solid #2a2a32; '
                    f'padding: 2px 10px; border-radius: 3px;">'
                    f'AG {ps["avant_garde_score"]:.0f} / EX {ps["exclusivity_score"]:.0f}</span>'
                )

            st.markdown(f"""
            <div class="script-card">
                <p class="script-number">Script {i+1} of {len(scripts)} {tone_badge}</p>
                <p class="script-hook">{script.get('hook', '')}</p>

                <p class="script-label">Visual & Narrative Direction</p>
                <p class="script-text">{script.get('body', '')}</p>

                <p class="script-label">Call to Action</p>
                <p class="script-text">{script.get('cta', '')}</p>

                <p class="script-label">Production Notes</p>
                <p class="script-notes">{script.get('style_notes', '')}</p>
            </div>""", unsafe_allow_html=True)

    # ── TAB: Tone Scanner ────────────────────────────────────────────────

    with tab_tone:
        if not tone_data:
            st.info("Tone scan data not available. Re-run analysis.")
        else:
            agg = tone_data["aggregate"]

            st.markdown('<p class="section-label">Aggregate Tone Analysis</p>', unsafe_allow_html=True)

            g1, g2, g3 = st.columns([1, 1, 1], gap="medium")

            with g1:
                st.markdown(f"""
                <div class="metric-card" style="padding: 2rem;">
                    <p class="metric-label" style="margin-bottom: 1rem;">Overall Grade</p>
                    <div class="grade-badge">{agg['grade']}</div>
                    <p class="metric-sub" style="margin-top: 0.8rem;">{agg['grade_label']}</p>
                </div>""", unsafe_allow_html=True)

            with g2:
                st.plotly_chart(
                    create_tone_gauge(agg["avant_garde_score"], "AVANT-GARDE", "#d4d4d8"),
                    use_container_width=True, key="gauge_ag"
                )

            with g3:
                st.plotly_chart(
                    create_tone_gauge(agg["exclusivity_score"], "EXCLUSIVITY", "#909096"),
                    use_container_width=True, key="gauge_ex"
                )

            st.markdown("---")

            # Score breakdown bars
            st.markdown('<p class="section-label">Score Decomposition</p>', unsafe_allow_html=True)

            bd1, bd2 = st.columns(2, gap="large")

            with bd1:
                st.markdown("**Avant-Garde Components**")
                ab = agg["avant_garde_breakdown"]
                for label, key, max_val in [
                    ("Lexicon Density", "keyword_score", 30),
                    ("Rhetorical Devices", "rhetorical_score", 40),
                    ("Vocabulary Depth", "vocab_score", 20),
                    ("Rhythm Disruption", "rhythm_score", 15),
                    ("Fragment Usage", "fragment_score", 15),
                ]:
                    val = ab[key]
                    pct = min(val / max(max_val, 1) * 100, 100)
                    st.markdown(f"""
                    <div style="margin-bottom: 0.3rem;">
                        <span style="font-size: 0.75rem; color: #8a8a94;">{label}</span>
                        <span style="float: right; font-family: JetBrains Mono; font-size: 0.7rem;
                                     color: #d4d4d8;">{val:.1f}</span>
                        <div class="tone-bar-container">
                            <div class="tone-bar-fill" style="width: {pct}%; background: #d4d4d8;"></div>
                        </div>
                    </div>""", unsafe_allow_html=True)

            with bd2:
                st.markdown("**Exclusivity Components**")
                eb = agg["exclusivity_breakdown"]
                for label, key, max_val in [
                    ("Lexicon Density", "keyword_score", 30),
                    ("Insider Codes", "insider_bonus", 25),
                    ("Elevated Language", "elevated_bonus", 20),
                    ("Scarcity Signals", "scarcity_bonus", 20),
                ]:
                    val = eb[key]
                    pct = min(val / max(max_val, 1) * 100, 100)
                    st.markdown(f"""
                    <div style="margin-bottom: 0.3rem;">
                        <span style="font-size: 0.75rem; color: #8a8a94;">{label}</span>
                        <span style="float: right; font-family: JetBrains Mono; font-size: 0.7rem;
                                     color: #909096;">{val:.1f}</span>
                        <div class="tone-bar-container">
                            <div class="tone-bar-fill" style="width: {pct}%; background: #909096;"></div>
                        </div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("---")

            # Detected keywords
            kw1, kw2 = st.columns(2, gap="large")
            with kw1:
                st.markdown("**Detected Avant-Garde Keywords**")
                if agg["matched_ag_keywords"]:
                    st.markdown(" ".join(f"`{k}`" for k in agg["matched_ag_keywords"]))
                else:
                    st.markdown("*No avant-garde keywords detected in generated copy.*")
            with kw2:
                st.markdown("**Detected Exclusivity Keywords**")
                if agg["matched_ex_keywords"]:
                    st.markdown(" ".join(f"`{k}`" for k in agg["matched_ex_keywords"]))
                else:
                    st.markdown("*No exclusivity keywords detected in generated copy.*")

            # Recommendations
            if agg["recommendations"]:
                st.markdown("---")
                st.markdown('<p class="section-label">Recommendations</p>', unsafe_allow_html=True)
                for rec in agg["recommendations"]:
                    st.markdown(f'<div class="recommendation-item">{rec}</div>', unsafe_allow_html=True)

            # Per-script breakdown
            st.markdown("---")
            with st.expander("Per-Script Tone Scores"):
                for ps in tone_data.get("per_script", []):
                    hook_preview = ps.get("hook_preview", "")[:70]
                    st.markdown(
                        f"**Script {ps['script_number']}** — "
                        f"AG: `{ps['avant_garde_score']}` / EX: `{ps['exclusivity_score']}` / "
                        f"Grade: `{ps['grade']}` — *\"{hook_preview}...\"*"
                    )

    # ── TAB: Export ──────────────────────────────────────────────────────

    with tab_export:
        st.markdown('<p class="section-label">Export Reports</p>', unsafe_allow_html=True)

        st.markdown("""
        <div class="card">
            <p style="color: #c8c8d0; font-size: 0.9rem; line-height: 1.7;">
                Download the complete Market Intelligence Report in your preferred format.
                Both formats include vibe analysis, tone scan results, all generated scripts,
                and actionable recommendations.</p>
        </div>""", unsafe_allow_html=True)

        e1, e2 = st.columns(2, gap="medium")

        safe_name = brand_name.lower().replace(" ", "_") if brand_name else "brand"

        with e1:
            st.markdown("""
            <div class="card" style="text-align: center; padding: 2rem;">
                <p style="font-size: 2rem; margin-bottom: 0.5rem;">PDF</p>
                <p style="font-size: 0.75rem; color: #7a7a86; margin-bottom: 1rem;">
                    Formatted report for presentations and stakeholder review</p>
            </div>""", unsafe_allow_html=True)
            pdf_bytes = bytes(generate_pdf(results, scripts, tone_data))
            st.download_button(
                label="DOWNLOAD PDF",
                data=pdf_bytes,
                file_name=f"{safe_name}_market_intelligence.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

        with e2:
            st.markdown("""
            <div class="card" style="text-align: center; padding: 2rem;">
                <p style="font-size: 2rem; margin-bottom: 0.5rem;">MD</p>
                <p style="font-size: 0.75rem; color: #7a7a86; margin-bottom: 1rem;">
                    Markdown file for docs, wikis, and version-controlled briefs</p>
            </div>""", unsafe_allow_html=True)
            md_content = generate_markdown(results, scripts, tone_data)
            st.download_button(
                label="DOWNLOAD MARKDOWN",
                data=md_content,
                file_name=f"{safe_name}_market_intelligence.md",
                mime="text/markdown",
                use_container_width=True,
            )


# ── Footer ───────────────────────────────────────────────────────────────────

st.markdown("""
<div class="footer">
    <p class="footer-text">Market Intelligence Dashboard&ensp;&ensp;/&ensp;&ensp;Brand Vibe Analysis&ensp;&ensp;/&ensp;&ensp;Content Generation&ensp;&ensp;/&ensp;&ensp;Tone Scanning</p>
</div>
""", unsafe_allow_html=True)
