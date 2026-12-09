import streamlit as st
import feedparser
import pandas as pd
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="Google News Scraper",
    page_icon="📰",
    layout="wide"
)

# =====================================================
# FUNCTIONS
# =====================================================

def build_rss_url(keyword, language):
    language_map = {
        "Indonesia": ("id", "ID"),
        "English": ("en", "US"),
        "Malaysia": ("ms", "MY"),
        "Japan": ("ja", "JP"),
        "Arabic": ("ar", "SA"),
    }

    hl, country = language_map.get(language, ("id", "ID"))

    query = quote(keyword)

    return (
        f"https://news.google.com/rss/search?"
        f"q={query}"
        f"&hl={hl}"
        f"&gl={country}"
        f"&ceid={country}:{hl}"
    )


def extract_source(entry):
    try:
        if hasattr(entry, "source"):
            return entry.source.title
    except Exception:
        pass

    title = entry.get("title", "")

    if " - " in title:
        try:
            return title.rsplit(" - ", 1)[1]
        except Exception:
            pass

    return "Unknown"


def parse_news(keyword, language):

    rss_url = build_rss_url(keyword, language)

    feed = feedparser.parse(rss_url)

    records = []

    for item in feed.entries:

        published = None

        if hasattr(item, "published_parsed") and item.published_parsed:
            published = datetime(
                *item.published_parsed[:6],
                tzinfo=timezone.utc
            )

        records.append({
            "Judul": item.get("title", ""),
            "Media": extract_source(item),
            "Tanggal": published,
            "Link": item.get("link", "")
        })

    return pd.DataFrame(records)


def filter_date(df, period):

    if df.empty:
        return df

    if period == "Semua":
        return df

    now = datetime.now(timezone.utc)

    if period == "24 Jam Terakhir":
        cutoff = now - timedelta(days=1)

    elif period == "7 Hari Terakhir":
        cutoff = now - timedelta(days=7)

    elif period == "30 Hari Terakhir":
        cutoff = now - timedelta(days=30)

    else:
        return df

    return df[df["Tanggal"] >= cutoff]


def prepare_display(df):

    if df.empty:
        return df

    temp = df.copy()

    temp["Tanggal"] = temp["Tanggal"].dt.strftime(
        "%Y-%m-%d %H:%M"
    )

    return temp


# =====================================================
# HEADER
# =====================================================

st.title("📰 Google News Scraper")
st.caption(
    "Cari dan kumpulkan berita dari Google News RSS"
)

# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.header("⚙️ Pencarian")

    keyword = st.text_input(
        "Kata Kunci",
        placeholder="contoh: AI, Microsoft, konstruksi"
    )

    language = st.selectbox(
        "Bahasa",
        [
            "Indonesia",
            "English",
            "Malaysia",
            "Japan",
            "Arabic"
        ]
    )

    period = st.selectbox(
        "Rentang Waktu",
        [
            "Semua",
            "24 Jam Terakhir",
            "7 Hari Terakhir",
            "30 Hari Terakhir"
        ]
    )

    search_button = st.button(
        "🔍 Cari Berita",
        use_container_width=True,
        type="primary"
    )

# =====================================================
# MAIN CONTENT
# =====================================================

if not search_button:

    st.info(
        "Masukkan kata kunci di panel kiri lalu klik **Cari Berita**."
    )

# =====================================================
# SEARCH
# =====================================================

if search_button:

    if not keyword.strip():
        st.warning("Masukkan kata kunci terlebih dahulu.")
        st.stop()

    with st.spinner("Mengambil berita dari Google News..."):

        df = parse_news(keyword, language)

        if df.empty:
            st.warning("Tidak ditemukan berita.")
            st.stop()

        df = filter_date(df, period)

        if df.empty:
            st.warning(
                "Tidak ada berita yang sesuai dengan filter waktu."
            )
            st.stop()

        df = (
            df.sort_values(
                by="Tanggal",
                ascending=False
            )
            .reset_index(drop=True)
        )

        display_df = prepare_display(df)

        # =================================================
        # SUMMARY
        # =================================================

        st.subheader("📊 Ringkasan")

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "Total Berita",
                len(display_df)
            )

        with c2:
            st.metric(
                "Total Media",
                display_df["Media"].nunique()
            )

        with c3:
            st.metric(
                "Filter",
                period
            )

        st.divider()

        # =================================================
        # TABLE
        # =================================================

        st.subheader("🗂 Hasil Pencarian")

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

        # =================================================
        # DOWNLOAD
        # =================================================

        csv_file = display_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇ Download CSV",
            data=csv_file,
            file_name="google_news_results.csv",
            mime="text/csv"
        )

        st.divider()

        # =================================================
        # PREVIEW ARTICLES
        # =================================================

        st.subheader("📰 Preview Artikel")

        for i, row in display_df.head(20).iterrows():

            with st.container():

                st.markdown(
                    f"### {i+1}. {row['Judul']}"
                )

                col1, col2 = st.columns([1, 4])

                with col1:
                    st.write("**Media**")
                    st.write("**Tanggal**")

                with col2:
                    st.write(row["Media"])
                    st.write(row["Tanggal"])

                st.markdown(
                    f"{row['Link']}"
                )

                st.divider()
                # =================================================
# FOOTER
# =================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        padding:10px;
        border-radius:10px;
        color:white;
        background:linear-gradient(90deg,#0F4C81,#00A8E8);
    ">
        <h4 style="margin-bottom:5px;">
            📰 Google News Scraper
        </h4>
        <p style="margin-top:0;">
            Deploy by <b>King EmYu</b>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
# =================================================
# FOOTER
# =================================================

st.markdown("---")
st.markdown(
    """
    <div style="text-align:center;color:gray;font-size:14px;">
        📰 Google News Scraper<br>
        Deploy by <b>King EmYu</b>
    </div>
    """,
    unsafe_allow_html=True
)