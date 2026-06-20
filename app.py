from pathlib import Path
import base64
import math
import pandas as pd
import streamlit as st

# Label tampilan untuk skenario agar tabel tidak menampilkan kode teknis
SCENARIO_LABEL_MAP = {
    "baseline": "Baseline",
    "fiscal_only": "Fiskal ekspansif",
    "monetary_only": "Moneter ekspansif",
    "policy_mix": "Bauran fiskal-moneter",
}

def _labelize_scenario_table(data):
    try:
        if hasattr(data, "columns"):
            data = data.copy()
            if "scenario" in data.columns:
                data["scenario"] = data["scenario"].replace(SCENARIO_LABEL_MAP)
                data = data.rename(columns={"scenario": "Skenario"})
            if "Skenario" in data.columns:
                data["Skenario"] = data["Skenario"].replace(SCENARIO_LABEL_MAP)
    except Exception:
        pass
    return data

_original_st_dataframe = st.dataframe
_original_st_table = st.table

def _dataframe_with_scenario_labels(data=None, *args, **kwargs):
    return _original_st_dataframe(_labelize_scenario_table(data), *args, **kwargs)

def _table_with_scenario_labels(data=None, *args, **kwargs):
    return _original_st_table(_labelize_scenario_table(data), *args, **kwargs)

st.dataframe = _dataframe_with_scenario_labels
st.table = _table_with_scenario_labels


from pyecharts import options as opts
from pyecharts.charts import Line, Bar
from streamlit_echarts import st_pyecharts



def build_unsia_watermark_css() -> str:
    here = Path(__file__).resolve()

    candidates = [
        Path(".streamlit/unsia_logo.png"),
        Path(".streamlit/unsia_logo.jpg"),
        here.parent.parent.parent / ".streamlit" / "unsia_logo.png",
        here.parent.parent.parent / ".streamlit" / "unsia_logo.jpg",
    ]

    for logo_path in candidates:
        if logo_path.exists():
            suffix = logo_path.suffix.lower()
            mime = "image/png" if suffix == ".png" else "image/jpeg"
            encoded = base64.b64encode(logo_path.read_bytes()).decode("utf-8")

            return f"""
    .stApp::before {{
        content: "";
        position: fixed;
        inset: 0;
        background-image: url("data:{mime};base64,{encoded}");
        background-repeat: no-repeat;
        background-position: center 56%;
        background-size: min(72vw, 860px);
        opacity: 0.14;
        filter: grayscale(0%);
        pointer-events: none;
        z-index: 0;
    }}

    .stApp > header,
    .stApp > .main {{
        position: relative;
        z-index: 1;
    }}
"""
    return """
    .stApp > header,
    .stApp > .main {
        position: relative;
        z-index: 1;
    }
"""

UNSIA_WATERMARK_CSS = build_unsia_watermark_css()


st.set_page_config(
    page_title="Analisis Kebijakan Pemerintah dalam Mengatasi Resesi Indonesia 2020 dengan Model IS-LM",
    page_icon="📊",
    layout="wide",
)


st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at 10% 8%, rgba(119, 150, 189, 0.26), transparent 28%),
            radial-gradient(circle at 90% 12%, rgba(196, 212, 232, 0.30), transparent 30%),
            radial-gradient(circle at 78% 86%, rgba(214, 226, 241, 0.38), transparent 34%),
            linear-gradient(135deg, #dde8f4 0%, #f7fbff 46%, #e5edf7 100%) !important;
        color: #102033 !important;
    }

    [data-testid="stSidebar"] {
        background:
            radial-gradient(circle at top left, rgba(255, 255, 255, 0.55), transparent 36%),
            linear-gradient(180deg, #d8e5f2 0%, #eef5fb 100%) !important;
        border-right: 1px solid #c4d2e2;
    }

    .sidebar-card {
        background: rgba(255, 255, 255, 0.62);
        border: 1px solid #c8d6e6;
        border-radius: 15px;
        padding: 13px 14px;
        margin-top: 14px;
        box-shadow: 0 7px 18px rgba(15, 35, 60, 0.055);
    }

    .sidebar-card-title {
        font-weight: 700;
        color: #0b1f3a;
        margin-bottom: 6px;
        font-size: 0.95rem;
    }

    .sidebar-card-text {
        color: #20384f;
        font-size: 0.86rem;
        line-height: 1.45;
    }

    .sidebar-pill {
        display: inline-block;
        background: #ffffff;
        border: 1px solid #cbd9e8;
        border-radius: 999px;
        padding: 4px 9px;
        margin: 3px 3px 3px 0;
        color: #17324d;
        font-size: 0.78rem;
        font-weight: 600;
    }

    .block-container {
        max-width: 1220px;
        padding-top: 1.8rem;
        padding-bottom: 2.5rem;
    }

    h1, h2, h3 {
        color: #0b1f3a !important;
        letter-spacing: -0.02em;
    }

    .dashboard-subtitle {
        color: #234260;
        font-weight: 700;
        font-size: 1.22rem;
        line-height: 1.35;
        margin-top: -0.10rem;
        margin-bottom: 1.95rem;
    }

    div[data-testid="stMetric"] {
        background: #ffffff !important;
        border: 1px solid #d7e0ea;
        border-radius: 16px;
        padding: 15px 16px;
        box-shadow: 0 8px 22px rgba(15, 35, 60, 0.07);
    }

    div[data-testid="stMetric"] label {
        color: #17324d !important;
    }

    div[data-testid="stMetricValue"] {
        color: #0b1f3a !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255, 255, 255, 0.70);
        border-color: #c8d5e3 !important;
        box-shadow: 0 8px 22px rgba(15, 35, 60, 0.045);
    }

    iframe {
        background: #ffffff !important;
        border-radius: 18px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
    }

    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.78);
        border-radius: 999px;
        padding: 6px 12px;
        border: 1px solid #d8e2ee;
    }

    .stTabs [aria-selected="true"] {
        background: #0b3a6f !important;
        color: white !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    f"<style>{UNSIA_WATERMARK_CSS}</style>",
    unsafe_allow_html=True,
)

SCENARIO_LABELS = {
    "baseline": "Baseline",
    "fiscal_only": "Fiskal ekspansif",
    "monetary_only": "Moneter ekspansif",
    "policy_mix": "Bauran fiskal-moneter",
}

CHART_SCENARIO_LABELS = {
    "baseline": "𝐵𝑎𝑠𝑒𝑙𝑖𝑛𝑒",
    "fiscal_only": "Fiskal ekspansif",
    "monetary_only": "Moneter ekspansif",
    "policy_mix": "Bauran fiskal-moneter",
}

SCENARIO_ORDER = ["baseline", "fiscal_only", "monetary_only", "policy_mix"]


def find_file(relative_path: str) -> Path:
    relative_path = Path(relative_path)
    here = Path(__file__).resolve()

    candidates = [
        Path.cwd() / relative_path,
        here.parent / relative_path,
        here.parent.parent / relative_path,
        here.parent.parent.parent / relative_path,
    ]

    for path in candidates:
        if path.exists():
            return path

    return candidates[0]


def make_period_label(df: pd.DataFrame) -> pd.Series:
    if "period" in df.columns:
        return df["period"].astype(str)

    if "year" in df.columns and "quarter" in df.columns:
        return df["year"].astype(int).astype(str) + "Q" + df["quarter"].astype(int).astype(str)

    if "period_id" in df.columns:
        s = df["period_id"].astype(str)
        return s.str.slice(0, 4) + "Q" + s.str.slice(4, 5)

    return pd.Series(range(1, len(df) + 1)).astype(str)


def period_sort_key(label: str):
    label = str(label)
    if "Q" in label:
        year, quarter = label.split("Q")
        return int(year) * 10 + int(quarter)
    return label


@st.cache_data
def load_data():
    sim_path = find_file("output/is_lm_simulation_output.csv")
    summary_path = find_file("output/is_lm_summary_by_scenario.csv")
    notes_path = find_file("output/is_lm_interpretation_notes.txt")

    df = pd.read_csv(sim_path)
    summary = pd.read_csv(summary_path)

    df.columns = [str(c).strip() for c in df.columns]
    summary.columns = [str(c).strip() for c in summary.columns]

    df["period_label"] = make_period_label(df)
    df["period_sort"] = df["period_label"].map(period_sort_key)
    df["scenario_key"] = df["scenario"].astype(str).str.strip()
    df["scenario_label"] = df["scenario_key"].map(SCENARIO_LABELS).fillna(df["scenario_key"])
    df["scenario_order"] = df["scenario_key"].map(
        {scenario: i for i, scenario in enumerate(SCENARIO_ORDER)}
    ).fillna(99)

    summary["scenario_key"] = summary["scenario"].astype(str).str.strip()
    summary["scenario_label"] = summary["scenario_key"].map(SCENARIO_LABELS).fillna(summary["scenario_key"])
    summary["scenario_order"] = summary["scenario_key"].map(
        {scenario: i for i, scenario in enumerate(SCENARIO_ORDER)}
    ).fillna(99)

    df = df.sort_values(["period_sort", "scenario_order"])
    summary = summary.sort_values("scenario_order")

    notes = ""
    if notes_path.exists():
        notes = notes_path.read_text(encoding="utf-8", errors="ignore")

    return df, summary, notes


def num(value, ndigits=4):
    if pd.isna(value):
        return None
    return round(float(value), ndigits)


def fmt(value, ndigits=2):
    if value is None or pd.isna(value):
        return "-"
    return f"{float(value):,.{ndigits}f}"


def get_summary_value(summary: pd.DataFrame, scenario_key: str, col: str):
    row = summary[summary["scenario_key"] == scenario_key]
    if row.empty or col not in summary.columns:
        return None
    return row.iloc[0][col]


def y_axis_range(df: pd.DataFrame, value_col: str):
    values = pd.to_numeric(df[value_col], errors="coerce").dropna()

    if values.empty:
        return None, None

    lo = float(values.min())
    hi = float(values.max())

    if value_col == "y_star":
        y_min = math.floor((lo - 5) / 50) * 50
        y_max = math.ceil((hi + 5) / 50) * 50
        return y_min, y_max

    if value_col == "r_star":
        y_min = math.floor((lo - 0.05) / 0.25) * 0.25
        y_max = math.ceil((hi + 0.05) / 0.25) * 0.25
        return round(y_min, 2), round(y_max, 2)

    lo = min(0.0, lo)
    hi = max(0.0, hi)
    span = hi - lo

    if span <= 0:
        span = max(abs(hi), 1.0) * 0.10

    pad = span * 0.12

    if value_col == "y_change_from_baseline":
        y_min = math.floor((lo - pad) / 25) * 25
        y_max = math.ceil((hi + pad) / 25) * 25
        return y_min, y_max

    y_min = round(lo - pad, 3)
    y_max = round(hi + pad, 3)
    return y_min, y_max


def line_chart(df: pd.DataFrame, value_col: str, title: str, y_name: str):
    periods = sorted(df["period_label"].unique(), key=period_sort_key)
    y_min, y_max = y_axis_range(df, value_col)

    chart = Line(init_opts=opts.InitOpts(height="430px", bg_color="#ffffff"))
    chart.set_colors(["#536dfe", "#ef553b", "#00cc96", "#ab63fa"])
    chart.add_xaxis(periods)

    for scenario in SCENARIO_ORDER:
        sub = df[df["scenario_key"] == scenario].copy()
        if sub.empty:
            continue

        sub = sub.set_index("period_label").reindex(periods)
        values = [num(v) for v in sub[value_col].tolist()]

        chart.add_yaxis(
            series_name=CHART_SCENARIO_LABELS.get(scenario, SCENARIO_LABELS[scenario]),
            y_axis=values,
            is_symbol_show=True,
            symbol_size=6,
            label_opts=opts.LabelOpts(is_show=False),
            linestyle_opts=opts.LineStyleOpts(width=2),
        )

    chart.set_global_opts(
        title_opts=opts.TitleOpts(
            title=title,
            title_textstyle_opts=opts.TextStyleOpts(
                font_weight="bold",
                font_size=16,
                color="#102033",
            ),
        ),
        tooltip_opts=opts.TooltipOpts(trigger="axis"),
        legend_opts=opts.LegendOpts(
            pos_top="8%",
            textstyle_opts=opts.TextStyleOpts(color="#102033"),
        ),
        xaxis_opts=opts.AxisOpts(
            name="Periode",
            axislabel_opts=opts.LabelOpts(
                rotate=35,
                interval=0,
                margin=12,
                color="#102033",
                font_size=11,
            ),
            name_textstyle_opts=opts.TextStyleOpts(color="#102033"),
            axisline_opts=opts.AxisLineOpts(
                linestyle_opts=opts.LineStyleOpts(color="#102033")
            ),
            splitline_opts=opts.SplitLineOpts(
                is_show=True,
                linestyle_opts=opts.LineStyleOpts(color="#e6edf5")
            ),
        ),
        yaxis_opts=opts.AxisOpts(
            name=y_name,
            min_=y_min,
            max_=y_max,
            axislabel_opts=opts.LabelOpts(color="#102033"),
            name_textstyle_opts=opts.TextStyleOpts(color="#102033"),
            axisline_opts=opts.AxisLineOpts(
                linestyle_opts=opts.LineStyleOpts(color="#102033")
            ),
            splitline_opts=opts.SplitLineOpts(
                is_show=True,
                linestyle_opts=opts.LineStyleOpts(color="#e6edf5")
            ),
        ),
    )

    return chart


def bar_chart(summary: pd.DataFrame, value_col: str, title: str, y_name: str):
    labels = [
        CHART_SCENARIO_LABELS.get(k, label)
        for k, label in zip(summary["scenario_key"], summary["scenario_label"])
    ]
    values = [num(v) for v in summary[value_col].tolist()]

    chart = Bar(init_opts=opts.InitOpts(height="390px", bg_color="#ffffff"))
    chart.set_colors(["#536dfe"])
    chart.add_xaxis(labels)
    chart.add_yaxis(
        "",
        values,
        label_opts=opts.LabelOpts(is_show=True, color="#102033"),
    )

    chart.set_global_opts(
        title_opts=opts.TitleOpts(
            title=title,
            title_textstyle_opts=opts.TextStyleOpts(
                font_weight="bold",
                font_size=16,
                color="#102033",
            ),
        ),
        tooltip_opts=opts.TooltipOpts(trigger="axis"),
        xaxis_opts=opts.AxisOpts(
            axislabel_opts=opts.LabelOpts(rotate=15, color="#102033"),
            name_textstyle_opts=opts.TextStyleOpts(color="#102033"),
            axisline_opts=opts.AxisLineOpts(
                linestyle_opts=opts.LineStyleOpts(color="#102033")
            ),
        ),
        yaxis_opts=opts.AxisOpts(
            name=y_name,
            axislabel_opts=opts.LabelOpts(color="#102033"),
            name_textstyle_opts=opts.TextStyleOpts(color="#102033"),
            axisline_opts=opts.AxisLineOpts(
                linestyle_opts=opts.LineStyleOpts(color="#102033")
            ),
            splitline_opts=opts.SplitLineOpts(
                is_show=True,
                linestyle_opts=opts.LineStyleOpts(color="#e6edf5")
            ),
        ),
    )

    return chart


def main():
    df, summary, notes = load_data()

    st.markdown(
        """
        <h1 style="line-height:1.18; margin-bottom:0.7rem;">
        Analisis Kebijakan Pemerintah dalam Mengatasi Resesi Indonesia 2020 dengan Model IS-LM
        </h1>
        <div class="dashboard-subtitle">
            Kelompok 5 - Ekonomi Makro (AK209) - Universitas Siber Asia
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        Visualisasi ini menyajikan hasil simulasi IS-LM berbasis data makro triwulanan Indonesia.
        Data diolah sebagai <em>input model</em>, dihitung melalui program <em>Fortran</em>, lalu hasilnya
        divisualisasikan secara interaktif menggunakan <em>Streamlit</em> dan <em>pyecharts/ECharts</em>.
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("Pengaturan Tampilan")
        selected_labels = st.multiselect(
            "Skenario yang ditampilkan",
            options=[SCENARIO_LABELS[s] for s in SCENARIO_ORDER],
            default=[SCENARIO_LABELS[s] for s in SCENARIO_ORDER],
        )

        st.markdown(
            """
            <div class="sidebar-card">
                <div class="sidebar-card-title">Konteks Analisis</div>
                <div class="sidebar-card-text">
                    Model IS-LM digunakan untuk membaca dampak kebijakan fiskal ekspansif
                    dan kebijakan moneter ekspansif terhadap <em>output</em> keseimbangan serta
                    suku bunga dalam konteks resesi Indonesia 2020.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="sidebar-card">
                <div class="sidebar-card-title">Variabel Utama</div>
                <span class="sidebar-pill">Y*</span>
                <span class="sidebar-pill">r*</span>
                <span class="sidebar-pill">ΔY</span>
                <span class="sidebar-pill">Δr</span>
                <div class="sidebar-card-text" style="margin-top:7px;">
                    Y* menunjukkan <em>output</em> keseimbangan, r* menunjukkan suku bunga keseimbangan,
                    sedangkan ΔY dan Δr menunjukkan perubahan terhadap <em>baseline</em>.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="sidebar-card">
                <div class="sidebar-card-title">Perbandingan Skenario</div>
                <div class="sidebar-card-text">
                    Perbandingan utama dilakukan antara <em>baseline</em> dan tiga skenario kebijakan.
                    Perhatikan arah perubahan Y* dan r* untuk melihat apakah <em>output</em> meningkat
                    serta apakah suku bunga cenderung naik atau menurun pada setiap skenario.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    label_to_key = {label: key for key, label in SCENARIO_LABELS.items()}
    selected_scenarios = [label_to_key[label] for label in selected_labels]

    if not selected_scenarios:
        st.warning("Pilih minimal satu skenario di sidebar.")
        return

    df_view = df[df["scenario_key"].isin(selected_scenarios)].copy()
    summary_view = summary[summary["scenario_key"].isin(selected_scenarios)].copy()

    st.subheader("KPI Utama: Bauran Fiskal-Moneter")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Rata-rata Y* (_output_ keseimbangan)",
        fmt(get_summary_value(summary, "policy_mix", "avg_y_star"), 2),
    )
    c2.metric(
        "Rata-rata ΔY (perubahan _output_)",
        fmt(get_summary_value(summary, "policy_mix", "avg_y_change"), 2),
    )
    c3.metric(
        "Rata-rata r* (suku bunga keseimbangan)",
        fmt(get_summary_value(summary, "policy_mix", "avg_r_star"), 2),
    )
    c4.metric(
        "Rata-rata Δr (perubahan suku bunga)",
        fmt(get_summary_value(summary, "policy_mix", "avg_r_change"), 4),
    )

    st.divider()

    st.subheader("Perbandingan Hasil Simulasi")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "Y*",
            "r*",
            "ΔY",
            "Δr",
            "Tabel Ringkasan",
        ]
    )

    with tab1:
        st_pyecharts(
            line_chart(
                df_view,
                "y_star",
                "Grafik 1. Y* (𝑂𝑢𝑡𝑝𝑢𝑡 Keseimbangan) per Skenario",
                "Y* / 𝑜𝑢𝑡𝑝𝑢𝑡 keseimbangan",
            ),
            height="460px",
        )

    with tab2:
        st_pyecharts(
            line_chart(
                df_view,
                "r_star",
                "Grafik 2. r* (Suku Bunga Keseimbangan) per Skenario",
                "r* / suku bunga keseimbangan",
            ),
            height="460px",
        )

    with tab3:
        st_pyecharts(
            line_chart(
                df_view,
                "y_change_from_baseline",
                "Grafik 3. ΔY (Perubahan 𝑂𝑢𝑡𝑝𝑢𝑡) dari 𝐵𝑎𝑠𝑒𝑙𝑖𝑛𝑒",
                "ΔY / perubahan 𝑜𝑢𝑡𝑝𝑢𝑡 dari 𝑏𝑎𝑠𝑒𝑙𝑖𝑛𝑒",
            ),
            height="460px",
        )

    with tab4:
        st_pyecharts(
            line_chart(
                df_view,
                "r_change_from_baseline",
                "Grafik 4. Δr (Perubahan Suku Bunga) dari 𝘉𝘢𝘴𝘦𝘭𝘪𝘯𝘦",
                "Δr / perubahan suku bunga dari baseline",
            ),
            height="460px",
        )

    with tab5:
        visible_cols = [
            "scenario",
            "avg_y_star",
            "avg_r_star",
            "avg_y_change",
            "avg_r_change",
            "max_y_change",
            "total_crowding_out_risk",
            "liquidity_trap_quarters",
            "avg_investment_response_proxy",
        ]
        visible_cols = [c for c in visible_cols if c in summary_view.columns]

        st.dataframe(summary_view[visible_cols], use_container_width=True)

        b1, b2 = st.columns(2)
        with b1:
            st_pyecharts(
                bar_chart(
                    summary_view,
                    "avg_y_star",
                    "Rata-rata Y* (𝑂𝑢𝑡𝑝𝑢𝑡 Keseimbangan) per Skenario",
                    "Rata-rata Y*",
                ),
                height="420px",
            )

        with b2:
            st_pyecharts(
                bar_chart(
                    summary_view,
                    "avg_y_change",
                    "Rata-rata ΔY (Perubahan 𝑂𝑢𝑡𝑝𝑢𝑡) per Skenario",
                    "Rata-rata ΔY",
                ),
                height="420px",
            )

    st.divider()

    baseline_y = fmt(get_summary_value(summary, "baseline", "avg_y_star"), 2)
    baseline_r = fmt(get_summary_value(summary, "baseline", "avg_r_star"), 2)
    fiscal_dy = fmt(get_summary_value(summary, "fiscal_only", "avg_y_change"), 2)
    fiscal_dr = fmt(get_summary_value(summary, "fiscal_only", "avg_r_change"), 4)
    monetary_dy = fmt(get_summary_value(summary, "monetary_only", "avg_y_change"), 2)
    monetary_dr = fmt(get_summary_value(summary, "monetary_only", "avg_r_change"), 4)
    mix_dy = fmt(get_summary_value(summary, "policy_mix", "avg_y_change"), 2)
    mix_dr = fmt(get_summary_value(summary, "policy_mix", "avg_r_change"), 4)

    st.subheader("Temuan Utama")

    r1c1, r1c2 = st.columns(2)
    r2c1, r2c2 = st.columns(2)

    with r1c1:
        with st.container(border=True):
            st.markdown("### ① _Baseline_")
            st.markdown(
                f"""
                _Baseline_ menghasilkan Y* (_output_ keseimbangan) sekitar **{baseline_y} triliun**
                dan r* (suku bunga keseimbangan) sekitar **{baseline_r}%**. Nilai ini digunakan
                sebagai titik pembanding model, bukan klaim bahwa ekonomi aktual selalu berada
                pada angka tersebut.
                """
            )

    with r1c2:
        with st.container(border=True):
            st.markdown("### ② Kebijakan fiskal ekspansif")
            st.markdown(
                f"""
                Skenario kebijakan fiskal ekspansif menaikkan rata-rata _output_ sebesar
                **{fiscal_dy} triliun**, tetapi r* juga naik tipis sebesar **{fiscal_dr} poin**.
                Pola ini menunjukkan adanya risiko _crowding out_ yang kecil.
                """
            )

    with r2c1:
        with st.container(border=True):
            st.markdown("### ③ Kebijakan moneter ekspansif")
            st.markdown(
                f"""
                Skenario kebijakan moneter ekspansif menaikkan rata-rata _output_ sebesar
                **{monetary_dy} triliun** dan menurunkan r* sebesar **{monetary_dr} poin**.
                Hal ini menunjukkan efek LM yang bergeser ke kanan/bawah.
                """
            )

    with r2c2:
        with st.container(border=True):
            st.markdown("### ④ Bauran fiskal-moneter")
            st.markdown(
                f"""
                Bauran fiskal-moneter menghasilkan kenaikan _output_ terbesar, yaitu rata-rata
                **{mix_dy} triliun** dari _baseline_, sambil menjaga r* tetap lebih rendah sebesar
                **{mix_dr} poin** dari _baseline_.
                """
            )
    st.subheader("Batasan Model")

    with st.container(border=True):
        st.markdown(
            """
            - _Baseline_ digunakan sebagai titik pembanding model, bukan klaim bahwa kondisi aktual
              selalu sama dengan _baseline_.
            - Model IS-LM menyederhanakan ekonomi menjadi interaksi pasar barang dan pasar uang,
              sehingga hasilnya lebih tepat dibaca sebagai alat bantu analisis, bukan prediksi resmi.
            - _Shock_ fiskal dan moneter dibaca sebagai skenario simulasi untuk melihat arah perubahan
              Y* dan r*, bukan estimasi kausal yang sempurna.
            - Risiko _crowding out_ dan _liquidity trap_ adalah indikator model yang perlu ditafsirkan
              secara hati-hati.
            """
        )

    st.subheader("Sumber Data")

    with st.container(border=True):
        st.markdown("#### Sumber data numerik")
        st.markdown(
            """
            Data angka yang digunakan dalam simulasi berasal dari **Badan Pusat Statistik (BPS)**
            dan **Bank Indonesia (BI)**. BPS digunakan untuk variabel riil seperti PDB ADHK menurut
            pengeluaran, konsumsi pemerintah, PMTB/investasi, dan TPT/Sakernas. BI digunakan untuk
            BI7DRR, M2/JUB, serta IHK/CPI/SEKI.

            - [BPS: Produk Domestik Bruto Indonesia Menurut Pengeluaran 2018-2022](https://www.bps.go.id/id/publication/2023/05/31/05ffbefe00913ff250539c41/produk-domestik-bruto-indonesia-menurut-pengeluaran--2018-2022.html)
            - [BPS: Tingkat Pengangguran Terbuka menurut Provinsi](https://www.bps.go.id/indicator/6/543/1/tingkat-pengangguran-terbuka-menurut-provinsi.html)
            - [Bank Indonesia: BI-Rate / BI7DRR](https://www.bi.go.id/id/statistik/indikator/bi-rate.aspx)
            - [Bank Indonesia: Statistik Ekonomi dan Keuangan Indonesia / SEKI](https://www.bi.go.id/id/statistik/ekonomi-keuangan/seki/default.aspx)
            - [Bank Indonesia: Publikasi Perkembangan Uang Beredar](https://www.bi.go.id/id/publikasi/laporan/default.aspx?kategori=perkembangan+uang+beredar&periode=)
            """
        )

    with st.container(border=True):
        st.markdown("#### Sumber konteks kebijakan")
        st.markdown(
            """
            Informasi **Kementerian Keuangan** digunakan untuk menjelaskan konteks kebijakan
            APBN/PEN 2020. Informasi ini dipakai sebagai dasar narasi kebijakan fiskal selama pandemi,
            bukan sebagai klaim bahwa seluruh angka PEN dimasukkan langsung ke program Fortran.

            - [Kemenkeu: Dukungan Program PEN Bangkitkan UMKM](https://anggaran.kemenkeu.go.id/in/post/dukungan-program-pen-bangkitkan-umkm)
            - [JDIH Kemenkeu: Program Pemulihan Ekonomi Nasional](https://jdih.kemenkeu.go.id/kamus-hukum/program-pemulihan-ekonomi-nasional?id=04b5a0f1c4c2ddd240d417de0991efc1)
            """
        )

    with st.container(border=True):
        st.markdown("#### Pengolahan data")
        st.markdown(
            """
            Data dari BPS dan BI disusun menjadi data triwulanan 2019Q1-2022Q4 agar dapat digunakan
            dalam simulasi IS-LM. Tahun 2019 dipakai sebagai kondisi pembanding sebelum pandemi,
            sedangkan 2020Q2-2020Q4 dipakai sebagai periode utama krisis. Hasil simulasi kemudian
            ditampilkan dalam dashboard ini untuk membandingkan _baseline_, kebijakan fiskal ekspansif,
            kebijakan moneter ekspansif, dan bauran fiskal-moneter.
            """
        )


if __name__ == "__main__":
    main()
