import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Customer Segmentation Dashboard",
    page_icon="🧩",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# THEME — inspired by "colored segments" idea
# Each customer segment has its own visual identity
# ============================================================
COLORS = {
    "bg": "#0F1116",
    "card": "#1A1D27",
    "card_alt": "#20242F",
    "border": "#2A2E3A",
    "text": "#EAEBF0",
    "text_dim": "#8B8FA3",
    "low": "#4ECDC4",       # Spending Low    - turquoise
    "average": "#FFD166",   # Spending Average - golden yellow
    "high": "#EF476F",      # Spending High   - pink/red
    "accent": "#7B61FF",    # creative purple
}

st.markdown(f"""
<style>
    .stApp {{
        background-color: {COLORS['bg']};
        color: {COLORS['text']};
    }}

    [data-testid="stSidebar"] {{
        background-color: {COLORS['card']};
        border-right: 1px solid {COLORS['border']};
    }}

    h1, h2, h3 {{
        color: {COLORS['text']} !important;
        font-family: 'Helvetica Neue', sans-serif;
    }}

    /* ===== KPI CARDS ===== */
    .kpi-card {{
        background: linear-gradient(145deg, {COLORS['card']} 0%, {COLORS['card_alt']} 100%);
        border: 1px solid {COLORS['border']};
        border-radius: 16px;
        padding: 22px 20px;
        position: relative;
        overflow: hidden;
    }}
    .kpi-card::before {{
        content: "";
        position: absolute;
        top: 0; left: 0;
        width: 5px; height: 100%;
        background: var(--accent-color, {COLORS['accent']});
    }}
    .kpi-label {{
        font-size: 13px;
        color: {COLORS['text_dim']};
        text-transform: uppercase;
        letter-spacing: 1.2px;
        margin-bottom: 6px;
        font-weight: 600;
    }}
    .kpi-value {{
        font-size: 34px;
        font-weight: 800;
        color: {COLORS['text']};
        line-height: 1.1;
    }}

    /* ===== SECTION TITLES ===== */
    .section-title {{
        font-size: 20px;
        font-weight: 700;
        color: {COLORS['text']};
        margin: 28px 0 14px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid {COLORS['border']};
    }}
    .section-title span {{
        color: {COLORS['accent']};
    }}

    /* ===== TOP BANNER ===== */
    .top-banner {{
        background: linear-gradient(120deg, #1A1D27 0%, #23263A 50%, #1A1D27 100%);
        border-radius: 18px;
        padding: 28px 32px;
        margin-bottom: 24px;
        border: 1px solid {COLORS['border']};
    }}
    .top-banner h1 {{
        font-size: 30px;
        margin: 0;
        font-weight: 800;
    }}
    .top-banner p {{
        color: {COLORS['text_dim']};
        margin: 6px 0 0 0;
        font-size: 14px;
    }}

    [data-testid="stMetricValue"] {{ color: {COLORS['text']}; }}

    /* hide default footer/menu for clean look */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
</style>
""", unsafe_allow_html=True)


# ============================================================
# LOAD DATA
# ============================================================
@st.cache_data
def load_data():
    df = pd.read_csv("Customer_Segmentation_Clean.csv")
    return df

df = load_data()

# ============================================================
# SIDEBAR — FILTERS
# ============================================================
st.sidebar.markdown("## 🧩 Filters")
st.sidebar.markdown("---")

gender_filter = st.sidebar.multiselect(
    "Gender",
    options=df["Gender"].unique(),
    default=df["Gender"].unique()
)

spending_filter = st.sidebar.multiselect(
    "Spending Score",
    options=df["Spending_Score"].unique(),
    default=df["Spending_Score"].unique()
)

profession_filter = st.sidebar.multiselect(
    "Profession",
    options=sorted(df["Profession"].unique()),
    default=sorted(df["Profession"].unique())
)

age_range = st.sidebar.slider(
    "Age Range",
    int(df["Age"].min()), int(df["Age"].max()),
    (int(df["Age"].min()), int(df["Age"].max()))
)

# Apply filters
filtered_df = df[
    (df["Gender"].isin(gender_filter)) &
    (df["Spending_Score"].isin(spending_filter)) &
    (df["Profession"].isin(profession_filter)) &
    (df["Age"].between(age_range[0], age_range[1]))
]

# ============================================================
# TOP BANNER
# ============================================================
st.markdown(f"""
<div class="top-banner">
    <h1>🧩 Customer Segmentation Dashboard</h1>
    <p>Exploring behavioral and demographic customer segments</p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# KPI CARDS
# ============================================================
total_customers = len(filtered_df)
avg_age = filtered_df["Age"].mean() if total_customers > 0 else 0
avg_family = filtered_df["Family_Size"].mean() if total_customers > 0 else 0
high_spenders_pct = (filtered_df["Spending_Score"] == "High").mean() * 100 if total_customers > 0 else 0
married_pct = (filtered_df["Ever_Married"] == "Yes").mean() * 100 if total_customers > 0 else 0

kpi_data = [
    {"label": "Total Customers", "value": f"{total_customers:,}", "sub": "All Filtered Records", "color": COLORS["accent"]},
    {"label": "Average Age", "value": f"{avg_age:.0f}", "sub": "Years", "color": COLORS["low"]},
    {"label": "High Spenders", "value": f"{high_spenders_pct:.1f}%", "sub": "Of Filtered Customers", "color": COLORS["high"]},
    {"label": "Married Customers", "value": f"{married_pct:.1f}%", "sub": "Of Filtered Customers", "color": COLORS["average"]},
    {"label": "Avg Family Size", "value": f"{avg_family:.1f}", "sub": "Members per Household", "color": COLORS["accent"]},
]

kpi_cols = st.columns(5)
for col, kpi in zip(kpi_cols, kpi_data):
    with col:
        st.markdown(f"""
        <div class="kpi-card" style="--accent-color:{kpi['color']}">
            <div class="kpi-label">{kpi['label']}</div>
            <div class="kpi-value">{kpi['value']}</div>
        </div>
        """, unsafe_allow_html=True)

# ============================================================
# CHARTS — ROW 1
# ============================================================
st.markdown('<div class="section-title"><span>01</span> Spending Score Distribution</div>', unsafe_allow_html=True)

col1, col2 = st.columns([1, 1.4])

with col1:
    spend_counts = filtered_df["Spending_Score"].value_counts().reindex(["Low", "Average", "High"]).fillna(0)
    fig_donut = go.Figure(data=[go.Pie(
        labels=spend_counts.index,
        values=spend_counts.values,
        hole=0.62,
        marker=dict(colors=[COLORS["low"], COLORS["average"], COLORS["high"]],
                    line=dict(color=COLORS["bg"], width=3)),
        textinfo="label+percent",
        textfont=dict(size=13, color=COLORS["text"])
    )])
    fig_donut.update_layout(
        showlegend=False,
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["bg"],
        margin=dict(t=10, b=10, l=10, r=10),
        height=320
    )
    st.plotly_chart(fig_donut, use_container_width=True)

with col2:
    age_spend = filtered_df.groupby(["Age_Group", "Spending_Score"]).size().reset_index(name="Count")
    age_order = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
    fig_bar = px.bar(
        age_spend, x="Age_Group", y="Count", color="Spending_Score",
        category_orders={"Age_Group": age_order, "Spending_Score": ["Low", "Average", "High"]},
        color_discrete_map={"Low": COLORS["low"], "Average": COLORS["average"], "High": COLORS["high"]},
        barmode="stack"
    )
    fig_bar.update_layout(
        paper_bgcolor=COLORS["bg"], plot_bgcolor=COLORS["bg"],
        font_color=COLORS["text"],
        legend_title_text="Spending Score",
        xaxis_title="Age Group", yaxis_title="Number of Customers",
        margin=dict(t=10, b=10, l=10, r=10), height=320,
        xaxis=dict(gridcolor=COLORS["border"]), yaxis=dict(gridcolor=COLORS["border"])
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# ============================================================
# CHARTS — ROW 2
# ============================================================
st.markdown('<div class="section-title"><span>02</span> Customer Demographics</div>', unsafe_allow_html=True)

col3, col4 = st.columns([1.3, 1])

with col3:
    prof_counts = filtered_df["Profession"].value_counts().reset_index()
    prof_counts.columns = ["Profession", "Count"]
    fig_prof = px.bar(
        prof_counts.sort_values("Count"), x="Count", y="Profession", orientation="h",
        color="Count", color_continuous_scale=[COLORS["card_alt"], COLORS["accent"]]
    )
    fig_prof.update_layout(
        paper_bgcolor=COLORS["bg"], plot_bgcolor=COLORS["bg"],
        font_color=COLORS["text"], showlegend=False, coloraxis_showscale=False,
        xaxis_title="Number of Customers", yaxis_title="",
        margin=dict(t=10, b=10, l=10, r=10), height=360,
        xaxis=dict(gridcolor=COLORS["border"]), yaxis=dict(gridcolor=COLORS["border"])
    )
    st.plotly_chart(fig_prof, use_container_width=True)

with col4:
    gender_counts = filtered_df["Gender"].value_counts()
    fig_gender = go.Figure(data=[go.Pie(
        labels=gender_counts.index, values=gender_counts.values,
        hole=0.5,
        marker=dict(colors=[COLORS["accent"], COLORS["high"]], line=dict(color=COLORS["bg"], width=3)),
        textinfo="label+percent", textfont=dict(size=13, color=COLORS["text"])
    )])
    fig_gender.update_layout(
        showlegend=False, paper_bgcolor=COLORS["bg"], plot_bgcolor=COLORS["bg"],
        margin=dict(t=10, b=10, l=10, r=10), height=360
    )
    st.plotly_chart(fig_gender, use_container_width=True)

# ============================================================
# DATA TABLE
# ============================================================
st.markdown('<div class="section-title"><span>03</span> Detailed Data</div>', unsafe_allow_html=True)

with st.expander("📋 View Full Data Table", expanded=False):
    st.dataframe(filtered_df, use_container_width=True, height=400)
    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download Filtered Data", csv, "filtered_customers.csv", "text/csv")
