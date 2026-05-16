"""
Hajj 931 — search console for Female and Male registrant spreadsheets.
Run: streamlit run app.py
"""

from __future__ import annotations

import html
import re
from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
FEMALE_FILE = BASE_DIR / "Female 931.xlsx"
MALE_FILE = BASE_DIR / "Male 931.xlsx"

# Toolbar: short labels for phones (maps to internal scope).
SCOPE_FROM_SEG = {"Everyone": "both", "Women": "female", "Men": "male"}
SEG_OPTIONS = list(SCOPE_FROM_SEG.keys())

SOURCE_DISPLAY = {"Female": "Women", "Male": "Men"}

# Detail panel: (column name in display_df, plain-language label)
_DETAIL_ROWS: list[tuple[str, str]] = [
    ("Applicant Name", "Full name"),
    ("Passport No", "Passport number"),
    ("Gender", "Gender"),
    ("Women or men", "Women / men list"),
    ("No", "Row number"),
    ("Bldg No", "Building"),
    ("Box", "Box"),
    ("Gt/St", "Gt/St"),
    ("Office", "Office"),
    ("GATE", "Gate"),
    ("Sofa No", "Sofa number"),
    ("TNT", "TNT"),
]

_APP_CSS = """
<style>
    :root {
        --hx-text: #0f172a;
        --hx-muted: #64748b;
        --hx-border: #e2e8f0;
        --hx-surface: #f8fafc;
        --hx-card: #ffffff;
        --hx-accent: #0d9488;
        --hx-safe-top: env(safe-area-inset-top, 0px);
        --hx-safe-bottom: env(safe-area-inset-bottom, 0px);
        --hx-safe-left: env(safe-area-inset-left, 0px);
        --hx-safe-right: env(safe-area-inset-right, 0px);
    }
    /* Desktop / tablet: clean white shell */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stAppViewContainer"] > section.main > div {
        background-color: #ffffff !important;
        color: var(--hx-text) !important;
    }
    [data-testid="stHeader"] {
        background-color: rgba(255, 255, 255, 0.96) !important;
    }
    .stApp {
        font-family: system-ui, -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI",
            Roboto, "Helvetica Neue", Arial, sans-serif;
        -webkit-text-size-adjust: 100%;
        color: var(--hx-text) !important;
    }
    section.main h1, section.main h2, section.main h3, section.main h4, section.main h5,
    section.main .stMarkdown p, section.main .stMarkdown li, section.main .stCaption {
        color: var(--hx-text) !important;
    }
    section.main .stCaption {
        color: var(--hx-muted) !important;
    }
    /* Hide sidebar — single-column app */
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"] {
        display: none !important;
        width: 0 !important;
        min-width: 0 !important;
        visibility: hidden !important;
    }
    section.main > div {
        max-width: none !important;
    }
    /* Record detail modal */
    [data-testid="stDialog"] {
        border-radius: 20px !important;
    }
    [data-testid="stDialog"] p.hx-detail-name {
        font-size: 1.45rem !important;
    }
    [data-testid="stDialog"] .hx-detail-value {
        font-size: 1.12rem !important;
    }
    @media (max-width: 768px) {
        [data-testid="stDialog"] {
            max-width: calc(100vw - 24px) !important;
        }
    }
    /* Readable detail header when a table row is selected */
    p.hx-detail-name {
        font-size: 1.5rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.03em !important;
        margin: 0 0 0.35rem 0 !important;
        color: var(--hx-text) !important;
        line-height: 1.25 !important;
    }
    .hx-detail-value {
        font-size: 1.15rem !important;
        font-weight: 600 !important;
        color: #0f172a !important;
        line-height: 1.35 !important;
        margin-bottom: 0.85rem !important;
    }
    .hx-detail-label {
        font-size: 0.72rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.08em !important;
        color: #64748b !important;
        margin: 0 0 0.15rem 0 !important;
    }
    /* Inputs: readable + no iOS zoom on focus */
    .stTextInput input, .stTextInput textarea {
        font-size: max(16px, 1rem) !important;
        border-radius: 8px !important;
    }
    .stTextInput label { font-weight: 600 !important; color: var(--hx-text) !important; }
    .stRadio label { line-height: 1.45 !important; color: var(--hx-text) !important; }
    /* Metric “cards” */
    div[data-testid="stMetricContainer"] {
        background: var(--hx-card) !important;
        border: 1px solid var(--hx-border) !important;
        border-radius: 12px !important;
        padding: 0.85rem 1rem !important;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05);
    }
    div[data-testid="stMetricValue"] {
        font-size: clamp(1.35rem, 3.2vw, 1.6rem) !important;
        font-weight: 700 !important;
        color: var(--hx-text) !important;
    }
    div[data-testid="stMetricLabel"] label,
    div[data-testid="stMetricLabel"] p {
        font-size: 0.82rem !important;
        color: var(--hx-muted) !important;
        font-weight: 500 !important;
    }
    h1 {
        font-size: clamp(1.5rem, 4vw, 1.85rem) !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
        margin-bottom: 0.35rem !important;
    }
    .block-container {
        padding-top: 1.25rem !important;
        max-width: 1200px !important;
    }
    /* Primary download */
    .stDownloadButton button {
        min-height: 2.65rem;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    @media (max-width: 640px) {
        .stDownloadButton button { width: 100%; }
    }
    /* Alerts: dark text on light tint (works regardless of Streamlit alert variant). */
    div[data-testid="stAlert"] {
        border-radius: 10px !important;
        background-color: #f1f5f9 !important;
        border: 1px solid #cbd5e1 !important;
    }
    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] div.markdown-text-container,
    div[data-testid="stAlert"] span {
        color: #0f172a !important;
    }

    /* ---- Mobile: centered “phone” shell (reads like a native container) ---- */
    @media (max-width: 768px) {
        html {
            /* Smooth scrolling without rubber-band flash on iOS */
            overscroll-behavior-y: none;
        }
        .stApp {
            background: radial-gradient(120% 80% at 50% -10%, #334155 0%, #0f172a 42%, #020617 100%) fixed !important;
            padding-left: max(10px, var(--hx-safe-left)) !important;
            padding-right: max(10px, var(--hx-safe-right)) !important;
            overscroll-behavior-y: none;
        }
        /* Less “website”, more standalone app */
        [data-testid="stDecoration"],
        [data-testid="stToolbarDeployButton"],
        .stDeployButton,
        button[data-testid="baseButton-headerDeployApp"] {
            display: none !important;
        }
        [data-testid="stHeader"] {
            background: transparent !important;
            border-bottom: none !important;
            backdrop-filter: none !important;
            -webkit-backdrop-filter: none !important;
        }
        [data-testid="stHeader"] button,
        [data-testid="stHeader"] svg,
        [data-testid="stHeader"] [data-testid="stIconMaterialIcon"] {
            color: #f1f5f9 !important;
            fill: #f1f5f9 !important;
        }
        [data-testid="stAppViewContainer"] > section.main > div {
            background: transparent !important;
        }
        /* Rounded device panel — content lives inside */
        section.main .block-container {
            max-width: min(420px, calc(100vw - 20px)) !important;
            margin-left: auto !important;
            margin-right: auto !important;
            margin-top: max(6px, var(--hx-safe-top)) !important;
            margin-bottom: max(12px, var(--hx-safe-bottom)) !important;
            padding-left: 14px !important;
            padding-right: 14px !important;
            padding-top: 12px !important;
            padding-bottom: calc(14px + var(--hx-safe-bottom)) !important;
            border-radius: 28px !important;
            background: linear-gradient(165deg, #ccfbf1 0%, #ecfdf5 14%, #f8fafc 42%, #e2e8f0 100%) !important;
            box-shadow:
                0 0 0 1px rgba(255, 255, 255, 0.35),
                0 40px 80px -24px rgba(0, 0, 0, 0.55),
                inset 0 1px 0 rgba(255, 255, 255, 0.65) !important;
            min-height: calc(100dvh - 24px - var(--hx-safe-top) - var(--hx-safe-bottom)) !important;
        }
        /* In-app title */
        .hx-app-bar {
            text-align: center;
            padding: 10px 6px 14px;
            margin: -2px -2px 6px;
        }
        .hx-app-bar-title {
            font-size: 1.22rem;
            font-weight: 800;
            letter-spacing: -0.04em;
            color: #0f172a;
            line-height: 1.2;
        }
        .hx-app-bar-sub {
            font-size: 0.65rem;
            font-weight: 700;
            color: #0f766e;
            text-transform: uppercase;
            letter-spacing: 0.16em;
            margin-top: 8px;
        }
        section.main h1 {
            display: none !important;
        }
        /* Cards on the gradient canvas */
        section.main div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #ffffff !important;
            border-radius: 20px !important;
            border: none !important;
            box-shadow:
                0 6px 18px -8px rgba(15, 23, 42, 0.18),
                0 2px 6px -2px rgba(15, 23, 42, 0.08) !important;
            padding: 16px 14px 18px !important;
            margin-bottom: 14px !important;
        }
        div[data-testid="stMetricContainer"] {
            border-radius: 16px !important;
            border: none !important;
            background: rgba(255, 255, 255, 0.92) !important;
            box-shadow: 0 4px 14px -4px rgba(15, 23, 42, 0.12) !important;
        }
        div[data-testid="stHorizontalBlock"] {
            gap: 10px !important;
        }
        div[data-testid="stSegmentedControl"] {
            background: #e2e8f0 !important;
            border-radius: 16px !important;
            padding: 5px !important;
        }
        div[data-testid="stSegmentedControl"] button {
            border-radius: 12px !important;
            font-weight: 700 !important;
            font-size: 0.84rem !important;
            min-height: 2.9rem !important;
        }
        section.main .stTextInput input {
            border-radius: 16px !important;
            border-width: 2px !important;
            border-color: #cbd5e1 !important;
            background: #f8fafc !important;
            min-height: 3.15rem !important;
            font-size: 17px !important;
            padding: 0.7rem 1rem !important;
        }
        section.main .stTextInput input:focus {
            background: #ffffff !important;
            border-color: #0d9488 !important;
            box-shadow: 0 0 0 4px rgba(13, 148, 136, 0.22) !important;
        }
        div[data-testid="stDataFrame"],
        div[data-testid="stDataFrameResizable"] {
            min-height: 54vh !important;
            border-radius: 20px !important;
            overflow: hidden !important;
            border: 1px solid rgba(226, 232, 240, 0.98) !important;
            box-shadow: 0 8px 28px -12px rgba(15, 23, 42, 0.2) !important;
            background: #ffffff !important;
        }
        div[data-testid="stAlert"] {
            border-radius: 18px !important;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08) !important;
        }
        .stDownloadButton button {
            border-radius: 16px !important;
            min-height: 3.05rem !important;
            font-size: 1.02rem !important;
            font-weight: 700 !important;
            box-shadow: 0 12px 28px -8px rgba(13, 148, 136, 0.55) !important;
        }
        hr {
            margin: 0.85rem 0 !important;
            visibility: hidden !important;
            height: 1px !important;
        }
        section.main h5 {
            font-size: 0.72rem !important;
            font-weight: 800 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.12em !important;
            color: #475569 !important;
            margin: 0.5rem 0 0.2rem 0 !important;
        }
        /* iOS-style home indicator */
        .hx-home-indicator {
            width: 132px;
            height: 5px;
            margin: 18px auto 4px;
            border-radius: 99px;
            background: rgba(15, 23, 42, 0.22);
            box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.35);
        }
    }

    /* Desktop: keep normal title; hide mobile-only app bar row */
    @media (min-width: 769px) {
        .hx-app-bar {
            display: none !important;
        }
        .hx-home-indicator {
            display: none !important;
        }
    }
</style>
"""


@st.cache_data(show_spinner=False)
def load_combined() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df_f = pd.read_excel(FEMALE_FILE)
    df_m = pd.read_excel(MALE_FILE)
    if "Applicant Name Sur Name" in df_f.columns:
        df_f = df_f.rename(columns={"Applicant Name Sur Name": "Applicant Name"})
    df_f = df_f.copy()
    df_m = df_m.copy()
    df_f["_Source"] = "Female"
    df_m["_Source"] = "Male"
    combined = pd.concat([df_f, df_m], ignore_index=True)
    return df_f, df_m, combined


def mask_matches(df: pd.DataFrame, query: str) -> pd.Series:
    if not query.strip():
        return pd.Series(True, index=df.index)
    q = query.strip().lower()
    mask = pd.Series(False, index=df.index)
    display_cols = [c for c in df.columns if c != "_Source"]
    for col in display_cols:
        series = df[col]
        try:
            as_text = series.astype("string").fillna("")
        except (TypeError, ValueError):
            as_text = series.astype(str).replace({"nan": "", "NaT": ""})
        mask = mask | as_text.str.lower().str.contains(re.escape(q), regex=True, na=False)
    return mask


def friendly_table(df: pd.DataFrame, show_source: bool) -> pd.DataFrame:
    out = df.copy()
    if show_source and "_Source" in out.columns:
        out = out.rename(columns={"_Source": "Women or men"})
        out["Women or men"] = out["Women or men"].replace(SOURCE_DISPLAY)
    return out


def _format_cell(value: object) -> str | None:
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except TypeError:
        pass
    if isinstance(value, float) and not pd.isna(value) and value.is_integer():
        return str(int(value))
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return None
    return text


def _clear_record_selection() -> None:
    st.session_state["hx_records_table"] = {"selection": {"rows": []}}


def _render_record_detail_body(row: pd.Series) -> None:
    """Large, scannable fields for one registrant (used inside the modal)."""
    name_key = "Applicant Name"
    raw_title = _format_cell(row.get(name_key)) or "Selected record"
    title = html.escape(raw_title)

    st.markdown(
        f'<p class="hx-detail-name">{title}</p>',
        unsafe_allow_html=True,
    )
    pairs: list[tuple[str, str]] = []
    for col_name, label in _DETAIL_ROWS:
        if col_name == name_key:
            continue
        if col_name not in row.index:
            continue
        formatted = _format_cell(row[col_name])
        if formatted is None:
            continue
        pairs.append((label, html.escape(formatted)))

    for i in range(0, len(pairs), 2):
        left, right = pairs[i], pairs[i + 1] if i + 1 < len(pairs) else None
        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown(f'<p class="hx-detail-label">{left[0]}</p>', unsafe_allow_html=True)
            st.markdown(
                f'<p class="hx-detail-value">{left[1]}</p>',
                unsafe_allow_html=True,
            )
        with c_right:
            if right:
                st.markdown(f'<p class="hx-detail-label">{right[0]}</p>', unsafe_allow_html=True)
                st.markdown(
                    f'<p class="hx-detail-value">{right[1]}</p>',
                    unsafe_allow_html=True,
                )


@st.dialog(
    "Record details",
    width="large",
    dismissible=True,
    on_dismiss=_clear_record_selection,
)
def record_detail_modal(row: pd.Series) -> None:
    """Popup with full registrant details."""
    _render_record_detail_body(row)
    st.divider()
    if st.button("Close", type="primary", use_container_width=True, key="hx_modal_close"):
        _clear_record_selection()
        st.rerun()


def _mobile_app_bar() -> None:
    st.markdown(
        """
        <header class="hx-app-bar" role="banner">
            <div class="hx-app-bar-title" role="heading" aria-level="1">Registrar lookup</div>
            <div class="hx-app-bar-sub">Hajj · group 931</div>
        </header>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Hajj 931 — Registrar lookup",
        page_icon="📋",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    st.markdown(_APP_CSS, unsafe_allow_html=True)

    if not FEMALE_FILE.is_file() or not MALE_FILE.is_file():
        st.error(
            "Required data files are missing. Ensure these sit next to the app: "
            f"**{FEMALE_FILE.name}** and **{MALE_FILE.name}**."
        )
        st.stop()

    df_female, df_male, df_all = load_combined()
    total = len(df_all)
    n_female = len(df_female)
    n_male = len(df_male)

    _mobile_app_bar()
    st.title("Registrar lookup")
    with st.container(border=True):
        st.markdown("**Search & list**")
        seg_pick = st.segmented_control(
            "Which list?",
            options=SEG_OPTIONS,
            default="Everyone",
            key="hx_seg_list",
            help="Tap Everyone, Women, or Men before you search.",
            label_visibility="visible",
        )
        if seg_pick is None:
            seg_pick = "Everyone"
        if isinstance(seg_pick, (list, tuple)):
            seg_pick = seg_pick[0] if seg_pick else "Everyone"
        scope = SCOPE_FROM_SEG[str(seg_pick)]

        query = st.text_input(
            "Search",
            placeholder="Name, passport, gate, sofa, building…",
            help="You only need part of a word. Searches all columns. Leave empty to show the full list you chose.",
            key="hx_query_main",
            label_visibility="visible",
        )

    st.caption("Pick the list, search above, then **tap one row** in the table to open easy-to-read details.")

    if scope == "female":
        active = df_female.drop(columns=["_Source"], errors="ignore")
        show_source = False
    elif scope == "male":
        active = df_male.drop(columns=["_Source"], errors="ignore")
        show_source = False
    else:
        active = df_all
        show_source = True

    filtered = active.loc[mask_matches(active, query)].copy()
    n_match = len(filtered)

    st.divider()
    r1a, r1b = st.columns(2, gap="small")
    r2a, r2b = st.columns(2, gap="small")
    r1a.metric("Total on file", f"{total:,}", help="Women + men rows combined")
    r1b.metric("Women’s list", f"{n_female:,}")
    r2a.metric("Men’s list", f"{n_male:,}")
    r2b.metric("Showing now", f"{n_match:,}", help="Rows after list + text filters")

    if query.strip():
        st.success(f"**{n_match:,}** match(es) for your search. Review the table below.")
    else:
        st.info("No search text — showing everyone in the list you chose above.")

    if n_match == 0:
        st.warning("No matches. Try a shorter or different word (any column is searched).")
        st.stop()

    display_df = friendly_table(filtered, show_source=show_source)
    if show_source and "_Source" in filtered.columns:
        cols = ["Women or men"] + [c for c in display_df.columns if c != "Women or men"]
        display_df = display_df[cols]

    st.markdown("##### Results")
    st.caption("Tap a **single row** in the table (checkbox). A **popup** will open with full details.")

    _row_px = 34
    _table_h = int(min(880, max(420, 72 + min(n_match, 35) * _row_px)))
    table_state = st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=_table_h,
        key="hx_records_table",
        on_select="rerun",
        selection_mode="single-row",
    )

    selected_rows: list[int] = []
    try:
        if table_state is not None and hasattr(table_state, "selection"):
            sel = table_state.selection
            if sel is not None and hasattr(sel, "rows") and sel.rows is not None:
                selected_rows = [int(r) for r in sel.rows]
    except (TypeError, ValueError, AttributeError):
        selected_rows = []

    if selected_rows:
        ri = selected_rows[0]
        if 0 <= ri < len(display_df):
            record_detail_modal(display_df.iloc[ri])
        else:
            st.warning("That selection is no longer valid. Try tapping the row again.")
    else:
        st.info("Tap any row in the table to open the **detail popup**.")

    csv_bytes = filtered.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Export results",
        data=csv_bytes,
        file_name="hajj931_search_results.csv",
        mime="text/csv",
        type="primary",
        help="Downloads a CSV file you can open in Excel or similar.",
        use_container_width=True,
    )
    st.markdown('<div class="hx-home-indicator" aria-hidden="true"></div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
