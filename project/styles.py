"""
Premium AI SaaS Design System for GenAI Study Assistant.

Color Identity:
  - Deep Navy Blue : #003366
  - Royal Blue     : #4169E1
  - Surface White  : #FFFFFF
  - Soft Blue-Grey : #F3F6FB
  - Hairline Border: #DDE5F2
  - Body Slate     : #334866
"""

NAVY_ROYAL_CSS = """
<style>
    /* ---------------------------------------------------------------
       1. Global Canvas & Typography Hierarchy
    --------------------------------------------------------------- */
    .stApp {
        background-color: #F3F6FB;
        color: #0F2442;
    }

    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.8rem;
        max-width: 1220px;
    }

    h1, h2, h3, h4 {
        color: #003366;
        letter-spacing: -0.015em;
    }

    p, li, span, label {
        line-height: 1.55;
    }

    /* Hide Streamlit default footer & tighten header subtly */
    footer { visibility: hidden; }
    header[data-testid="stHeader"] {
        background: rgba(243, 246, 251, 0.86);
        backdrop-filter: blur(8px);
    }

    /* ---------------------------------------------------------------
       2. Sidebar Navigation (Deep Navy SaaS Rail)
    --------------------------------------------------------------- */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #00264D 0%, #003366 62%, #0B407A 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] small {
        color: #E6EEFA !important;
    }

    section[data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.14);
        margin: 0.9rem 0;
    }

    /* Sidebar Brand Block */
    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 0.72rem;
        padding: 0.3rem 0.15rem 0.25rem 0.15rem;
    }
    .sidebar-logo {
        width: 40px;
        height: 40px;
        border-radius: 11px;
        background: linear-gradient(135deg, #4169E1 0%, #6A90FF 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 6px 16px rgba(0, 18, 40, 0.35);
        flex-shrink: 0;
    }
    .sidebar-brand-title {
        font-size: 1rem;
        font-weight: 700;
        color: #FFFFFF !important;
        line-height: 1.2;
    }
    .sidebar-brand-sub {
        font-size: 0.72rem;
        color: #B6CCF0 !important;
        letter-spacing: 0.02em;
    }

    .sidebar-section-label {
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #9FBCEB !important;
        margin: 0.45rem 0 0.3rem 0.15rem;
    }

    /* Sidebar Radio Pills with Clear Active Indicator */
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 0.28rem;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background: transparent;
        border: 1px solid transparent;
        border-radius: 10px;
        padding: 0.5rem 0.7rem !important;
        transition: background 0.16s ease, border-color 0.16s ease, transform 0.14s ease;
        cursor: pointer;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background: rgba(255, 255, 255, 0.09);
        transform: translateX(2px);
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background: rgba(65, 105, 225, 0.34);
        border: 1px solid rgba(130, 165, 255, 0.55);
        box-shadow: inset 3px 0 0 #82A5FF;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {
        font-size: 0.9rem;
        font-weight: 500;
        color: #F2F6FF !important;
        margin: 0;
    }
    /* Hide the default circular radio dot for clean SaaS nav feel */
    section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
        display: none;
    }

    /* Sidebar Inputs */
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div,
    section[data-testid="stSidebar"] input {
        background-color: rgba(255, 255, 255, 0.10) !important;
        border-color: rgba(255, 255, 255, 0.22) !important;
        color: #FFFFFF !important;
        border-radius: 9px !important;
    }

    .sidebar-status-card {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 10px;
        padding: 0.65rem 0.78rem;
        margin-top: 0.4rem;
        font-size: 0.8rem;
    }

    /* ---------------------------------------------------------------
       3. Hero Section & Page Headers
    --------------------------------------------------------------- */
    .hero-card {
        background: linear-gradient(128deg, #002952 0%, #003366 50%, #4169E1 100%);
        border-radius: 18px;
        padding: 2rem 2.2rem;
        color: #FFFFFF;
        margin-bottom: 1.35rem;
        box-shadow: 0 14px 34px rgba(0, 51, 102, 0.16);
        position: relative;
        overflow: hidden;
    }
    .hero-card::after {
        content: "";
        position: absolute;
        right: -55px;
        top: -55px;
        width: 240px;
        height: 240px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(255, 255, 255, 0.14) 0%, rgba(255, 255, 255, 0) 70%);
        pointer-events: none;
    }
    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(255, 255, 255, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #FFFFFF;
        border-radius: 999px;
        padding: 0.25rem 0.8rem;
        font-size: 0.76rem;
        font-weight: 600;
        letter-spacing: 0.03em;
        margin-bottom: 0.75rem;
    }
    .hero-card h1 {
        color: #FFFFFF !important;
        font-size: 2.05rem;
        font-weight: 700;
        margin: 0 0 0.5rem 0;
        line-height: 1.2;
    }
    .hero-card p {
        color: #E0ECFF !important;
        font-size: 0.99rem;
        max-width: 720px;
        margin: 0;
    }

    .page-header {
        margin-bottom: 1.15rem;
    }
    .page-header h1 {
        font-size: 1.65rem;
        font-weight: 700;
        color: #003366;
        margin: 0 0 0.2rem 0;
    }
    .page-header p {
        color: #4A5F7E;
        font-size: 0.94rem;
        margin: 0;
    }

    /* ---------------------------------------------------------------
       4. KPI Stat Cards (Real Session Data)
    --------------------------------------------------------------- */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #DDE5F2;
        border-radius: 14px;
        padding: 1rem 1.15rem;
        box-shadow: 0 4px 16px rgba(0, 51, 102, 0.045);
        transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 22px rgba(0, 51, 102, 0.09);
        border-color: #B8CCF2;
    }
    .kpi-label {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #5A7090;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #003366;
        line-height: 1.15;
    }
    .kpi-sub {
        font-size: 0.76rem;
        color: #6B80A0;
        margin-top: 0.22rem;
    }

    /* ---------------------------------------------------------------
       5. Feature & Tool Cards
    --------------------------------------------------------------- */
    .saas-card {
        background: #FFFFFF;
        border: 1px solid #DDE5F2;
        border-radius: 14px;
        padding: 1.25rem 1.3rem;
        box-shadow: 0 4px 16px rgba(0, 51, 102, 0.045);
        transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
        margin-bottom: 0.7rem;
        min-height: 152px;
    }
    .saas-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 26px rgba(0, 51, 102, 0.10);
        border-color: #4169E1;
    }
    .card-icon {
        width: 38px;
        height: 38px;
        border-radius: 10px;
        background: #EEF3FF;
        border: 1px solid #D3E0FA;
        color: #4169E1;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1rem;
        margin-bottom: 0.75rem;
    }
    .saas-card h3 {
        color: #003366;
        font-size: 1.03rem;
        font-weight: 700;
        margin: 0 0 0.32rem 0;
    }
    .saas-card p {
        color: #4A5F7E;
        font-size: 0.88rem;
        margin: 0;
        line-height: 1.48;
    }

    .tool-mini-card {
        background: #FFFFFF;
        border: 1px solid #DDE5F2;
        border-top: 3px solid #4169E1;
        border-radius: 12px;
        padding: 0.9rem 1rem;
        box-shadow: 0 3px 12px rgba(0, 51, 102, 0.04);
        margin-bottom: 0.85rem;
    }
    .tool-mini-card h4 {
        font-size: 0.94rem;
        font-weight: 700;
        color: #003366;
        margin: 0 0 0.2rem 0;
    }
    .tool-mini-card p {
        font-size: 0.8rem;
        color: #546A8A;
        margin: 0;
    }

    /* ---------------------------------------------------------------
       6. Status Pills, Empty States & Citation Cards
    --------------------------------------------------------------- */
    .status-live {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        background: #DCFCE7;
        color: #166534;
        border: 1px solid #86EFAC;
        border-radius: 999px;
        padding: 0.24rem 0.78rem;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .status-demo {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        background: #FEF3C7;
        color: #92400E;
        border: 1px solid #FCD34D;
        border-radius: 999px;
        padding: 0.24rem 0.78rem;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .demo-chip {
        display: inline-block;
        background: #FEF3C7;
        color: #92400E;
        border: 1px solid #FCD34D;
        border-radius: 6px;
        padding: 0.1rem 0.48rem;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        margin-bottom: 0.35rem;
    }

    .empty-state {
        background: #FFFFFF;
        border: 1.5px dashed #B9CAE6;
        border-radius: 14px;
        padding: 1.8rem 1.5rem;
        text-align: center;
        margin: 0.6rem 0 1rem 0;
    }
    .empty-state h4 {
        color: #003366;
        margin: 0.35rem 0 0.3rem 0;
        font-size: 1.05rem;
    }
    .empty-state p {
        color: #546A8A;
        font-size: 0.89rem;
        margin: 0 auto;
        max-width: 520px;
    }

    .doc-file-card {
        background: #FFFFFF;
        border: 1px solid #DDE5F2;
        border-left: 4px solid #4169E1;
        border-radius: 10px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.55rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 2px 10px rgba(0, 51, 102, 0.04);
    }
    .doc-file-name {
        font-weight: 600;
        color: #003366;
        font-size: 0.9rem;
    }
    .doc-file-meta {
        font-size: 0.78rem;
        color: #5A7090;
    }

    .source-box {
        background: #FFFFFF;
        border: 1px solid #DDE5F2;
        border-left: 4px solid #4169E1;
        border-radius: 10px;
        padding: 0.85rem 1.05rem;
        margin-bottom: 0.65rem;
        box-shadow: 0 2px 8px rgba(0, 51, 102, 0.04);
    }

    .answer-panel {
        background: #FFFFFF;
        border: 1px solid #DDE5F2;
        border-radius: 14px;
        padding: 1.15rem 1.35rem;
        box-shadow: 0 4px 14px rgba(0, 51, 102, 0.045);
        margin-top: 0.5rem;
    }

    /* ---------------------------------------------------------------
       7. Modern Chat Bubbles
    --------------------------------------------------------------- */
    div[data-testid="stChatMessage"] {
        background: #FFFFFF;
        border: 1px solid #DDE5F2;
        border-radius: 14px;
        padding: 0.9rem 1.05rem;
        margin-bottom: 0.65rem;
        box-shadow: 0 2px 10px rgba(0, 51, 102, 0.035);
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {
        background: #EBF2FF;
        border-color: #C7D9FB;
    }

    /* ---------------------------------------------------------------
       8. Buttons & Interactive Controls
    --------------------------------------------------------------- */
    .stButton > button {
        border-radius: 9px;
        font-weight: 600;
        font-size: 0.88rem;
        transition: transform 0.14s ease, box-shadow 0.16s ease, background-color 0.16s ease;
        border: 1px solid #CEDAF0;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 14px rgba(0, 51, 102, 0.10);
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #003366 0%, #4169E1 100%);
        border: none;
        color: #FFFFFF;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #002952 0%, #3358CC 100%);
        color: #FFFFFF;
    }

    /* Clean Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.35rem;
        background: #EBF0F8;
        padding: 0.3rem;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 9px;
        font-weight: 600;
        font-size: 0.87rem;
        color: #294166;
        padding: 0.48rem 0.9rem;
    }
    .stTabs [aria-selected="true"] {
        background: #FFFFFF !important;
        color: #003366 !important;
        box-shadow: 0 2px 8px rgba(0, 51, 102, 0.08);
    }

    /* Drag & Drop Uploader Polish */
    section[data-testid="stFileUploaderDropzone"] {
        background: #FFFFFF;
        border: 1.5px dashed #8AA9E0;
        border-radius: 14px;
        padding: 1.25rem;
    }
    section[data-testid="stFileUploaderDropzone"]:hover {
        border-color: #4169E1;
        background: #F6F9FF;
    }

    /* ---------------------------------------------------------------
       9. Responsive Adjustments (Mobile & Tablet)
    --------------------------------------------------------------- */
    @media (max-width: 768px) {
        .block-container {
            padding: 1rem 0.85rem 2rem 0.85rem;
        }
        .hero-card {
            padding: 1.4rem 1.25rem;
        }
        .hero-card h1 {
            font-size: 1.5rem;
        }
        .saas-card {
            min-height: auto;
        }
    }
</style>
"""
