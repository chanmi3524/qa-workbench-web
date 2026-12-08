
from __future__ import annotations
import streamlit as st
import calendar
from html import escape

def inject_css():
    st.markdown("""
    <style>
    html, body {
        background: #f3f6fa;
    }

    /* 전체 PC 캔버스 고정 */
    .stApp {
        background: #f3f6fa;
        min-width: 0 !important;
    }
    [data-testid="stAppViewContainer"] {
        min-width: 0 !important;
        overflow-x: auto !important;
    }
    .block-container {
        max-width: none !important;
        min-width: 0 !important;
        padding-top: 0.7rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        padding-bottom: 1.3rem !important;
    }
    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
    }

    /* Streamlit 기본 여백/메뉴 정리 */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header[data-testid="stHeader"] {
        background: transparent;
        height: 0.35rem;
    }

    /* 실제 사이드바 */
    section[data-testid="stSidebar"] {
        width: 220px !important;
        min-width: 220px !important;
        max-width: 220px !important;
        background: #17304f !important;
        border-right: 0 !important;
    }
    section[data-testid="stSidebar"] > div {
        width: 220px !important;
        background: #17304f !important;
        padding-top: 14px !important;
    }
    section[data-testid="stSidebar"] * {
        color: #eaf1f8;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] {
        display: none !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button {
        width: 100% !important;
        justify-content: flex-start !important;
        background: transparent !important;
        color: #eaf1f8 !important;
        border: 0 !important;
        border-radius: 2px !important;
        min-height: 43px !important;
        padding: 8px 12px !important;
        font-size: 14px !important;
        font-weight: 500 !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {
        background: #2b5f99 !important;
        color: white !important;
    }

    /* Explicit sidebar states for current and older Streamlit DOM versions. */
    section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; }
    section[data-testid="stSidebar"] [data-testid="stExpander"],
    section[data-testid="stSidebar"] details,
    section[data-testid="stSidebar"] details > div,
    section[data-testid="stSidebar"] summary {
        background: #17304f !important;
        color: #eaf1f8 !important;
        border-color: #4a6480 !important;
    }
    section[data-testid="stSidebar"] details[open] > summary,
    section[data-testid="stSidebar"] summary:hover { background: #24476c !important; }
    section[data-testid="stSidebar"] button:not([data-testid="stSidebarCollapseButton"]) {
        background: #17304f !important;
        color: #eaf1f8 !important;
        width: 100% !important;
        border: 0 !important;
        justify-content: flex-start !important;
        min-height: 36px !important;
        padding: 6px 10px !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] button:hover,
    section[data-testid="stSidebar"] button:focus-visible { background: #2b5f99 !important; }
    section[data-testid="stSidebar"] button *,
    section[data-testid="stSidebar"] summary * { color: #eaf1f8 !important; }
    section[data-testid="stSidebar"] svg { color: #eaf1f8 !important; }
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .25rem !important; }

    /* Native radio navigation: no filled Streamlit buttons in submenus. */
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        background: #17304f !important; color: #eaf1f8 !important;
        width: 100% !important; padding: 8px 7px !important;
        border-radius: 5px; min-height: 34px; cursor: pointer;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover,
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        background: #2b5f99 !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label p,
    [data-testid="stSidebar"] [data-testid="stRadio"] label span { color: #fff !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] { gap: 2px !important; }
    [data-testid="stSidebar"] [data-testid="stButton"] button,
    [data-testid="stSidebar"] button[data-testid^="stBaseButton"] {
        background: #17304f !important; color: #fff !important; width: 100% !important;
    }
    [data-testid="stSidebar"] [data-testid="stButton"] button:hover,
    [data-testid="stSidebar"] button[data-testid^="stBaseButton"]:hover { background: #2b5f99 !important; }
    .qa-calendar-scroll { overflow-x:auto; }
    .qa-calendar-grid { display:grid; grid-template-columns:repeat(7,minmax(0,1fr)); gap: 5px; min-width: 650px; }
    .qa-cal-head { text-align:center; font-weight:700; color:#526780; padding:6px; }
    .qa-cal-cell { height:116px; min-width:0; overflow:hidden; background:#fff; border:1px solid #d6e0eb; border-radius:5px; padding:6px; box-sizing:border-box; }
    .qa-cal-cell.empty { background:#eaf0f6; }
    .qa-cal-cell.today { border:2px solid #2f80ed; }
    .qa-cal-day { font-weight:800; font-size:13px; margin-bottom:4px; color:#17304f; }
    .qa-cal-event { display:block; overflow:hidden; white-space:nowrap; text-overflow:ellipsis; font-size:11px; line-height:19px; padding:0 5px; margin:2px 0; border-radius:3px; background:#e8eef5; color:#344b67; }
    .qa-cal-event.inspection { background:#dcecff; color:#174b85; }
    .qa-cal-event.calibration { background:#fff0d8; color:#87520a; }
    .qa-cal-event.delivery { background:#dff3e8; color:#176342; }
    .qa-cal-event.private { background:#eee4fa; color:#613a91; }
    .qa-cal-more { color:#546b86; font-size:10px; line-height:15px; }
    .qa-cal-legend { display:flex; flex-wrap:wrap; gap:7px; margin:8px 0; }
    .sidebar-brand {
        display:flex;
        align-items:center;
        gap:10px;
        padding:4px 4px 17px 4px;
        margin-bottom:10px;
        border-bottom:1px solid rgba(255,255,255,.13);
    }
    .sidebar-logo {
        width:34px; height:34px;
        display:flex;
        align-items:center;
        justify-content:center;
        background:#2f80ed;
        color:white;
        font-size:20px;
        font-weight:800;
    }
    .sidebar-title {
        color:white;
        font-size:14px;
        font-weight:800;
        line-height:1.12;
    }
    .sidebar-user {
        color:#cbd8e7;
        font-size:11px;
        padding:12px 9px 5px 9px;
        margin-top:18px;
        border-top:1px solid rgba(255,255,255,.13);
    }

    /* 상단 */
    .qa-topbar {
        display:flex;
        align-items:center;
        justify-content:space-between;
        background:white;
        border:1px solid #dde5ee;
        min-height:58px;
        padding:0 18px;
        margin-bottom:12px;
    }
    .qa-brand {
        color:#102a43;
        font-size:27px;
        font-weight:800;
        letter-spacing:-0.5px;
    }
    .qa-search {
        width:58%;
        background:#f4f7fb;
        border:1px solid #e5ebf1;
        color:#6f8092;
        padding:9px 14px;
        font-size:12px;
    }
    .qa-user-top {
        color:#718096;
        font-size:12px;
    }

    .section-title {
        color:#17304f;
        font-size:18px;
        font-weight:800;
        margin:5px 0 10px;
    }
    .section-sub {
        color:#718096;
        font-size:12px;
        margin-top:-5px;
        margin-bottom:12px;
    }

    /* 카드 */
    .metric-card {
        background:white;
        border:1px solid #dbe3ec;
        min-height:105px;
        padding:14px 17px;
    }
    .metric-label { font-size:12px; color:#718096; }
    .metric-value { font-size:29px; font-weight:800; color:#102a43; margin:4px 0; }
    .metric-caption { font-size:11px; color:#8a98a8; }

    .calendar-cell {
        background:white;
        border:1px solid #cbd5df;
        min-height:104px;
        padding:7px;
        font-size:11px;
        color:#172b43;
    }
    .calendar-day {
        font-size:15px;
        font-weight:800;
        margin-bottom:5px;
    }

    /* 로그인 */
    .login-heading {
        text-align:center;
        margin-top:7vh;
        margin-bottom:18px;
    }
    .login-logo {
        display:inline-flex;
        width:48px;
        height:48px;
        align-items:center;
        justify-content:center;
        background:#2f80ed;
        color:white;
        font-size:26px;
        font-weight:800;
        margin-bottom:16px;
    }
    .login-title {
        font-size:34px;
        font-weight:800;
        color:#17304f;
        margin-bottom:4px;
    }
    .login-sub {
        color:#718096;
        font-size:13px;
    }
    .login-card {
        background:white;
        border:1px solid #dbe3ec;
        padding:0;
        box-shadow:0 12px 35px rgba(30,55,85,.08);
    }

    /* 모바일에서도 PC 레이아웃 유지 */
    @media (max-width: 700px) {
        .stApp,
        [data-testid="stAppViewContainer"] {
            min-width:1280px !important;
        }
        .block-container {
            min-width:1060px !important;
        }
        section[data-testid="stSidebar"] {
            display:block !important;
            transform:none !important;
            visibility:visible !important;
            width:220px !important;
            min-width:220px !important;
        }
        section[data-testid="stSidebar"] > div {
            width:220px !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)

def metric(label, value, caption=""):
    st.markdown(
        f"""<div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-caption">{caption}</div>
        </div>""",
        unsafe_allow_html=True
    )

def section_title(text, sub=None):
    st.markdown(f'<div class="section-title">{text}</div>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<div class="section-sub">{sub}</div>', unsafe_allow_html=True)


def calendar_html(year, month, events, today):
    """One CSS grid keeps all seven columns and week rows aligned."""
    kinds = {"inspection":"검사", "calibration":"검교정", "delivery":"납품", "task":"공용 업무", "private":"개인"}
    parts = ['<div class="qa-cal-legend">']
    for kind, label in kinds.items():
        parts.append(f'<span class="qa-cal-event {kind}">{label}</span>')
    parts.append('</div><div class="qa-calendar-scroll"><div class="qa-calendar-grid">')
    for label in ('월','화','수','목','금','토','일'):
        parts.append(f'<div class="qa-cal-head">{label}</div>')
    weeks = calendar.Calendar(firstweekday=0).monthdayscalendar(year, month)
    for week in weeks:
        for day in week:
            if not day:
                parts.append('<div class="qa-cal-cell empty"></div>')
                continue
            ds = f'{year:04d}-{month:02d}-{day:02d}'
            cls = ' today' if ds == today.isoformat() else ''
            parts.append(f'<div class="qa-cal-cell{cls}"><div class="qa-cal-day">{day}</div>')
            rows = events.get(ds, [])
            for kind, label in rows[:3]:
                kind = kind if kind in kinds else 'task'
                label = escape(str(label), quote=True)
                parts.append(f'<div class="qa-cal-event {kind}" title="{label}">{label}</div>')
            if len(rows)>3:
                parts.append(f'<div class="qa-cal-more">+{len(rows)-3}건 더 있음</div>')
            parts.append('</div>')
    parts.append('</div></div>')
    return ''.join(parts)
