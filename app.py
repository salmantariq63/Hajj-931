"""
Hajj 931 — search console for Female and Male registrant spreadsheets.
Run: streamlit run app.py
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
FEMALE_FILE = BASE_DIR / "Female 931.xlsx"
MALE_FILE = BASE_DIR / "Male 931.xlsx"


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


def main() -> None:
    st.set_page_config(
        page_title="Hajj 931 Search",
        page_icon="🔎",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("Hajj 931 registrant search")
    st.caption(
        "Search across **Female 931** and **Male 931** — names, passport numbers, gates, sofa numbers, and every other column."
    )

    if not FEMALE_FILE.is_file() or not MALE_FILE.is_file():
        st.error(
            f"Expected spreadsheets next to this app:\n- `{FEMALE_FILE.name}`\n- `{MALE_FILE.name}`"
        )
        st.stop()

    df_female, df_male, df_all = load_combined()
    total = len(df_all)
    n_female = len(df_female)
    n_male = len(df_male)

    with st.sidebar:
        st.header("Filters")
        scope = st.radio(
            "Search in",
            ("Both sheets", "Female only", "Male only"),
            horizontal=False,
        )
        query = st.text_input(
            "Your search",
            placeholder="Name, passport, gate, sofa no., building…",
        )
        st.markdown("---")
        st.markdown(
            "**Tip:** Partial matches work (e.g. `RABBANI`, `F41`, `3474`). "
            "Leave empty to see everyone."
        )

    if scope == "Female only":
        active = df_female.drop(columns=["_Source"], errors="ignore")
    elif scope == "Male only":
        active = df_male.drop(columns=["_Source"], errors="ignore")
    else:
        active = df_all

    filtered = active.loc[mask_matches(active, query)].copy()
    n_match = len(filtered)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total rows (both sheets)", f"{total:,}")
    m2.metric("Female records", f"{n_female:,}")
    m3.metric("Male records", f"{n_male:,}")
    m4.metric("Matching your search", f"{n_match:,}")

    if query.strip():
        st.success(f"Showing **{n_match:,}** row(s) matching **{query.strip()}**.")
    else:
        st.info("Showing all rows for the selected scope — type in the sidebar to narrow results.")

    if n_match == 0:
        st.warning("No rows match. Try a shorter or different keyword.")
        st.stop()

    show_source = scope == "Both sheets" and "_Source" in filtered.columns
    display_df = filtered
    if show_source:
        cols = ["_Source"] + [c for c in display_df.columns if c != "_Source"]
        display_df = display_df[cols]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=560,
    )

    csv_bytes = filtered.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Download results as CSV",
        data=csv_bytes,
        file_name="hajj931_search_results.csv",
        mime="text/csv",
        type="primary",
    )


if __name__ == "__main__":
    main()
