import os
import re
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
from wordcloud import WordCloud, STOPWORDS

# ----------------------------
# Config
# ----------------------------
DATA_PRIMARY = os.path.join(os.path.dirname(__file__), "..", "data", "metadata_clean.csv")
DATA_FALLBACK = os.path.join(os.path.dirname(__file__), "..", "data", "metadata.csv")

st.set_page_config(page_title="CORD-19 Data Explorer", layout="wide")

# ----------------------------
# Helpers
# ----------------------------
@st.cache_data(show_spinner=True)
def load_data():
    """Load cleaned data if available; else raw and minimally process."""
    load_kwargs = dict(dtype=str, low_memory=False, on_bad_lines='skip')
    path = DATA_PRIMARY if os.path.exists(DATA_PRIMARY) else DATA_FALLBACK
    df = pd.read_csv(path, **load_kwargs)

    # Normalize columns
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Ensure publish_time_dt and year exist
    if 'publish_time' in df.columns:
        df['publish_time_dt'] = pd.to_datetime(df['publish_time'], errors='coerce')
        df['year'] = df['publish_time_dt'].dt.year
    else:
        df['publish_time_dt'] = pd.NaT
        if 'year' not in df.columns:
            df['year'] = np.nan

    # Journal/source defaults
    if 'journal' in df.columns:
        df['journal'] = df['journal'].fillna('Unknown').replace('', 'Unknown')
    if 'source_x' in df.columns:
        df['source_x'] = df['source_x'].fillna('Unknown').replace('', 'Unknown')
    if 'source_y' in df.columns:
        df['source_y'] = df['source_y'].fillna('Unknown').replace('', 'Unknown')

    # Clean title for wordcloud
    if 'title' in df.columns:
        df['title_clean'] = (
            df['title'].fillna("")
            .str.lower()
            .str.replace(r'[^a-z0-9\s]', ' ', regex=True)
            .str.replace(r'\s+', ' ', regex=True)
            .str.strip()
        )
    else:
        df['title_clean'] = ""

    return df

def plot_year_counts(filtered):
    year_counts = filtered['year'].dropna().astype(int).value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(year_counts.index, year_counts.values)
    ax.set_title("Publications by Year")
    ax.set_xlabel("Year")
    ax.set_ylabel("Count")
    fig.tight_layout()
    return fig

def plot_top_journals(filtered, top_n=15):
    if 'journal' not in filtered.columns: 
        return None
    counts = filtered['journal'].value_counts().head(top_n).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(counts.index, counts.values)
    ax.set_title(f"Top Journals (Top {top_n})")
    ax.set_xlabel("Paper Count")
    fig.tight_layout()
    return fig

def plot_wordcloud(filtered):
    stopwords = set(STOPWORDS) | {
        'covid', 'covid-19', 'covid19', 'sars-cov-2', 'coronavirus',
        'study', 'analysis', 'using', 'use', 'new', 'based', 'case',
        'cases', 'effect', 'effects', 'systematic', 'review', 'pandemic'
    }
    titles = filtered['title_clean'].dropna()
    if titles.empty:
        return None
    # limit tokens for speed
    text = " ".join(titles.sample(min(len(titles), 150000), random_state=42))
    wc = WordCloud(width=1200, height=600, background_color='white', stopwords=stopwords).generate(text)
    fig, ax = plt.subplots(figsize=(10,5))
    ax.imshow(wc, interpolation='bilinear')
    ax.axis('off')
    ax.set_title("Word Cloud: Paper Titles")
    fig.tight_layout()
    return fig

# ----------------------------
# UI
# ----------------------------
st.title("CORD-19 Data Explorer")
st.write("Simple exploration of COVID-19 research papers (CORD-19 metadata).")

df = load_data()

# Sidebar Filters
with st.sidebar:
    st.header("Filters")
    # Year range
    years = df['year'].dropna()
    if not years.empty:
        y_min, y_max = int(years.min()), int(years.max())
        year_range = st.slider("Year range", y_min, y_max, (max(y_min, 2019), y_max))
    else:
        year_range = (2019, 2022)

    # Journal filter
    journals = []
    if 'journal' in df.columns:
        journals = df['journal'].dropna().unique().tolist()
        journals = sorted(journals)[:3000]  # just in case
        journal_sel = st.multiselect("Journal(s)", journals, default=[])
    else:
        journal_sel = []

    # Source filter (optional)
    source_col = 'source_x' if 'source_x' in df.columns else ('source_y' if 'source_y' in df.columns else None)
    source_sel = None
    if source_col:
        sources = sorted(df[source_col].dropna().unique().tolist())[:2000]
        source_sel = st.multiselect("Source(s)", sources, default=[])

# Apply Filters
filtered = df.copy()
filtered = filtered[(filtered['year'].notna()) & (filtered['year'].astype(float) >= year_range[0]) & (filtered['year'].astype(float) <= year_range[1])]

if journal_sel and 'journal' in filtered.columns:
    filtered = filtered[filtered['journal'].isin(journal_sel)]

if source_col and source_sel:
    filtered = filtered[filtered[source_col].isin(source_sel)]

# Layout
col1, col2 = st.columns([2, 1])

with col1:
    fig_year = plot_year_counts(filtered)
    st.pyplot(fig_year)

with col2:
    fig_journals = plot_top_journals(filtered)
    if fig_journals:
        st.pyplot(fig_journals)
    else:
        st.info("Journal column not found in this dataset snapshot.")

st.markdown("---")

fig_wc = plot_wordcloud(filtered)
if fig_wc:
    st.pyplot(fig_wc)
else:
    st.info("Not enough title text to generate a word cloud.")

st.markdown("---")
st.subheader("Sample of Data")
st.dataframe(filtered[['title','journal','publish_time','year','authors']].dropna(how='all').head(200))
