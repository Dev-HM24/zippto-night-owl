
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from html import escape

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Zippto | Night Owl Intelligence",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE = Path(__file__).resolve().parent
DATA = BASE / "dashboard_data"
REPORTS = BASE / "reports"

# ==========================================
# PREMIUM STYLING
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0B1120;
    color: #F1F5F9;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263247;
}

.kpi-card {
    background: linear-gradient(
        135deg, #172033, #111827
    );
    border: 1px solid #293548;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 12px;
    min-height: 120px;
}

.kpi-label {
    color: #94A3B8;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

.kpi-value {
    font-size: 30px;
    font-weight: 750;
    margin-top: 8px;
}

.kpi-note {
    color: #94A3B8;
    font-size: 12px;
    margin-top: 6px;
}

.executive-banner {
    background: #172033;
    border-left: 4px solid #818CF8;
    border-radius: 10px;
    padding: 22px;
    margin-bottom: 24px;
}

.section-label {
    color: #A5B4FC;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

.main-title {
    color: #F8FAFC;
    font-size: 40px;
    font-weight: 800;
    margin-bottom: 4px;
}

.subtitle {
    color: #94A3B8;
    font-size: 15px;
    margin-bottom: 25px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 600;
    padding: 12px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD PUBLIC AGGREGATED DATA
# ==========================================

@st.cache_data
def load_data():

    metrics = pd.read_csv(
        DATA / "public_metrics.csv"
    )

    repeat = pd.read_csv(
        DATA / "public_repeat_rates.csv",
        dtype={"week": str}
    )

    experiment = pd.read_csv(
        REPORTS / "experiment_summary.csv"
    )

    weekly = pd.read_csv(
        REPORTS / "experiment_weekly_lift.csv"
    )

    significance = pd.read_csv(
        REPORTS / "experiment_significance.csv"
    )

    incremental = pd.read_csv(
        REPORTS / "experiment_incremental_economics.csv"
    )

    randomisation = pd.read_csv(
        REPORTS / "experiment_randomisation.csv"
    )

    audit = pd.read_csv(
        REPORTS / "data_quality_audit.csv"
    )

    balance = pd.read_csv(
        REPORTS / "experiment_balance.csv"
    )

    return (
        metrics, repeat, experiment,
        weekly, significance, incremental,
        randomisation, audit, balance
    )


try:
    (
        metrics, repeat, experiment,
        weekly, significance, incremental,
        randomisation, audit, balance
    ) = load_data()

except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()

# ==========================================
# FORMATTING FUNCTIONS
# ==========================================

def money(value):
    sign = "−" if value < 0 else ""
    value = abs(value)

    if value >= 10000000:
        return f"{sign}₹{value / 10000000:.2f} Cr"

    if value >= 100000:
        return f"{sign}₹{value / 100000:.2f} L"

    return f"{sign}₹{value:,.2f}"


def percent(value):
    return f"{value:.2f}%"


def divide(a, b):
    return a / b if b else 0


def kpi(label, value, note="", color="#F8FAFC"):

    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">
                {escape(str(label))}
            </div>
            <div class="kpi-value"
                 style="color:{color}">
                {escape(str(value))}
            </div>
            <div class="kpi-note">
                {escape(str(note))}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def style_chart(fig, height=360):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font=dict(
            color="#E2E8F0",
            size=12
        ),
        height=height,
        margin=dict(l=30, r=25, t=50, b=30),
        legend=dict(
            orientation="h",
            y=-0.2
        )
    )

    fig.update_xaxes(
        gridcolor="#263247"
    )

    fig.update_yaxes(
        gridcolor="#263247"
    )

    return fig


def show_chart(fig, height=360):

    st.plotly_chart(
        style_chart(fig, height),
        use_container_width=True,
        config={"displaylogo": False}
    )


def aggregate(frame, dimensions):

    result = frame.groupby(
        dimensions,
        as_index=False
    ).agg(
        orders=("orders", "sum"),
        gross_gmv=("gross_gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        refunds=("refunds", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        store_cost=("store_cost", "sum"),
        contribution_margin=(
            "contribution_margin", "sum"
        ),
        on_time_orders=("on_time_orders", "sum")
    )

    denominator = result["orders"].replace(0, float("nan"))

    result["aov"] = (
        result["gross_gmv"] / denominator
    )

    result["margin_per_order"] = (
        result["contribution_margin"] / denominator
    )

    result["on_time_pct"] = (
        100 * result["on_time_orders"] / denominator
    )

    return result


# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.markdown("## 🌙 NIGHT OWL")

st.sidebar.caption(
    "Executive Intelligence Platform"
)

st.sidebar.divider()

st.sidebar.markdown("### Analysis filters")

city = st.sidebar.selectbox(
    "City",
    ["All"] + sorted(metrics["city"].unique())
)

band = st.sidebar.selectbox(
    "Hour band",
    ["All", "Day", "Night"],
    index=2
)

week = st.sidebar.selectbox(
    "Week since launch",
    ["All"] + sorted(metrics["week"].unique())
)

group = st.sidebar.selectbox(
    "Experiment group",
    ["All", "control", "free_delivery"],
    format_func=lambda x: {
        "All": "All groups",
        "control": "Control",
        "free_delivery": "Free delivery"
    }.get(x, x)
)

st.sidebar.divider()

st.sidebar.markdown("### Observation period")

st.sidebar.caption(
    "28 September – 22 November 2026"
)

st.sidebar.caption(
    "Night: 00:00–04:00 IST"
)

st.sidebar.caption(
    "8 post-launch weeks · 4 cities"
)

st.sidebar.info(
    "Operational tabs respond to all four filters. "
    "Experiment and data quality tabs show the "
    "complete study for valid comparisons."
)

# ==========================================
# APPLY FILTERS
# ==========================================

filtered = metrics.copy()

if city != "All":
    filtered = filtered[
        filtered["city"] == city
    ]

if band != "All":
    filtered = filtered[
        filtered["hour_band"] == band
    ]

if week != "All":
    filtered = filtered[
        filtered["week"] == week
    ]

if group != "All":
    filtered = filtered[
        filtered["experiment_group"] == group
    ]

if filtered.empty:
    st.warning("No records match these filters.")
    st.stop()

repeat_selection = repeat[
    (repeat["city"] == city)
    & (repeat["hour_band"] == band)
    & (repeat["week"] == str(week))
    & (repeat["experiment_group"] == group)
]

if repeat_selection.empty:
    st.error("Repeat-rate lookup is missing.")
    st.stop()

repeat_row = repeat_selection.iloc[0]

total_orders = int(filtered["orders"].sum())

gross_gmv = filtered["gross_gmv"].sum()

net_gmv = filtered["net_gmv"].sum()

margin = filtered["contribution_margin"].sum()

revenue = filtered["net_revenue"].sum()

rider_cost = filtered["rider_cost"].sum()

packaging_cost = filtered["packaging_cost"].sum()

store_cost = filtered["store_cost"].sum()

aov = divide(gross_gmv, total_orders)

margin_per_order = divide(margin, total_orders)

on_time = 100 * divide(
    filtered["on_time_orders"].sum(),
    total_orders
)

repeat_rate = repeat_row["repeat_rate_pct"]

margin_color = (
    "#34D399" if margin >= 0 else "#FB7185"
)

city_summary = aggregate(
    filtered, ["city", "hour_band"]
)

weekly_summary = aggregate(
    filtered, ["week"]
)

inc = incremental.iloc[0]

# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="section-label">
    INDIA AI OPEN 2026 · DATA ANALYST
</div>

<div class="main-title">
    🌙 Zippto | Night Owl Intelligence
</div>

<div class="subtitle">
    Unit economics · Customer behaviour ·
    Experiment intelligence
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Current selection: {city} cities | "
    f"{band} hours | Week: {week} | Group: {group}"
)

# ==========================================
# NAVIGATION
# ==========================================

(
    overview_tab,
    economics_tab,
    city_tab,
    experiment_tab,
    customer_tab,
    quality_tab
) = st.tabs([
    "Executive Overview",
    "Unit Economics",
    "City Performance",
    "Experiment Analysis",
    "Customer Behaviour",
    "Data Quality"
])

# ==========================================
# TAB 1: EXECUTIVE OVERVIEW
# ==========================================

with overview_tab:

    st.markdown("""
    <div class="executive-banner">
        <div class="section-label">
            FULL-STUDY EXECUTIVE RECOMMENDATION
        </div>
        <h3>Discontinue blanket free delivery</h3>
        <p>
            Free delivery increased night order frequency,
            but reduced contribution margin.
            The observed frequency lift faded by week eight.
            Prioritise targeted operational improvements
            in cities closer to break-even.
        </p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi(
            "Delivered orders",
            f"{total_orders:,}",
            "Current filter selection"
        )

    with c2:
        kpi(
            "Gross GMV",
            money(gross_gmv),
            "Before refunds"
        )

    with c3:
        kpi(
            "Average order value",
            money(aov),
            "Gross GMV / delivered orders"
        )

    c4, c5, c6 = st.columns(3)

    with c4:
        kpi(
            "Margin per order",
            money(margin_per_order),
            "After operating costs",
            margin_color
        )

    with c5:
        kpi(
            "Repeat rate",
            percent(repeat_rate),
            "Customers with 2+ selected orders"
        )

    with c6:
        kpi(
            "On-time delivery",
            percent(on_time),
            "Within promised delivery time"
        )

    kpi(
        "Total contribution margin",
        money(margin),
        "Net revenue minus all modelled costs",
        margin_color
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            city_summary,
            x="city",
            y="margin_per_order",
            color="hour_band",
            barmode="group",
            title="City profitability",
            labels={
                "margin_per_order": "Margin / order (₹)",
                "city": "City",
                "hour_band": "Hour band"
            },
            color_discrete_map={
                "Day": "#34D399",
                "Night": "#818CF8"
            }
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="#94A3B8"
        )

        show_chart(fig)

    with right:

        fig = px.line(
            weekly_summary,
            x="week",
            y="orders",
            markers=True,
            title="Weekly order volume",
            labels={
                "week": "Week",
                "orders": "Delivered orders"
            },
            color_discrete_sequence=["#818CF8"]
        )

        fig.update_xaxes(dtick=1)

        show_chart(fig)

    st.subheader("Experiment decision snapshot")

    st.caption(
        "Full experiment population — "
        "not affected by operational filters."
    )

    a, b, c = st.columns(3)

    with a:
        kpi(
            "Order frequency lift",
            f"+{inc['relative_order_lift_pct']:.2f}%",
            "Free delivery vs control",
            "#34D399"
        )

    with b:
        kpi(
            "Incremental orders",
            f"{inc['estimated_incremental_orders']:+,.0f}",
            "Estimated treatment impact"
        )

    with c:
        kpi(
            "Incremental margin",
            money(inc["estimated_incremental_margin"]),
            "Estimated treatment impact",
            "#FB7185"
        )

# ==========================================
# TAB 2: UNIT ECONOMICS
# ==========================================

with economics_tab:

    st.subheader("Contribution margin waterfall")

    st.caption(
        "Revenue-to-margin reconciliation "
        "for the current selection."
    )

    fig = go.Figure(
        go.Waterfall(
            orientation="v",
            measure=[
                "absolute",
                "relative",
                "relative",
                "relative",
                "total"
            ],
            x=[
                "Net revenue",
                "Rider cost",
                "Packaging",
                "Store cost",
                "Contribution"
            ],
            y=[
                revenue,
                -rider_cost,
                -packaging_cost,
                -store_cost,
                0
            ],
            connector={
                "line": {"color": "#64748B"}
            },
            increasing={
                "marker": {"color": "#34D399"}
            },
            decreasing={
                "marker": {"color": "#FB7185"}
            },
            totals={
                "marker": {
                    "color": margin_color
                }
            },
            text=[
                money(revenue),
                money(-rider_cost),
                money(-packaging_cost),
                money(-store_cost),
                money(margin)
            ],
            textposition="outside"
        )
    )

    fig.update_layout(
        title="Net revenue to contribution margin",
        yaxis_title="Amount (₹)"
    )

    show_chart(fig, 450)

    left, right = st.columns(2)

    with left:

        costs = pd.DataFrame({
            "Cost": [
                "Rider",
                "Packaging",
                "Store operations"
            ],
            "Amount": [
                rider_cost,
                packaging_cost,
                store_cost
            ]
        })

        fig = px.pie(
            costs,
            names="Cost",
            values="Amount",
            hole=0.65,
            title="Operating cost composition",
            color_discrete_sequence=[
                "#818CF8",
                "#38BDF8",
                "#FB7185"
            ]
        )

        show_chart(fig)

    with right:

        fig = px.line(
            weekly_summary,
            x="week",
            y="margin_per_order",
            markers=True,
            title="Weekly margin per order",
            color_discrete_sequence=["#A5B4FC"],
            labels={
                "week": "Week",
                "margin_per_order": "Margin / order (₹)"
            }
        )

        fig.add_hline(
            y=0,
            line_dash="dash"
        )

        show_chart(fig)

    st.subheader("Financial reconciliation")

    financial = pd.DataFrame({
        "Metric": [
            "Gross GMV",
            "Refunds",
            "Net GMV",
            "Net revenue",
            "Rider cost",
            "Packaging cost",
            "Store operating cost",
            "Contribution margin"
        ],
        "Amount (₹)": [
            gross_gmv,
            filtered["refunds"].sum(),
            net_gmv,
            revenue,
            rider_cost,
            packaging_cost,
            store_cost,
            margin
        ]
    })

    st.dataframe(
        financial.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Net revenue = 22% × "
        "(net GMV − discounts) + delivery fees. "
        "Store costs include zero-order store-nights "
        "when present within the observation period."
    )

# ==========================================
# TAB 3: CITY PERFORMANCE
# ==========================================

with city_tab:

    st.subheader("City performance comparison")

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            city_summary,
            x="city",
            y="orders",
            color="hour_band",
            barmode="group",
            title="Order volume by city",
            color_discrete_map={
                "Day": "#34D399",
                "Night": "#818CF8"
            }
        )

        show_chart(fig)

    with right:

        ranking = city_summary.sort_values(
            "margin_per_order"
        )

        fig = px.bar(
            ranking,
            x="margin_per_order",
            y="city",
            color="hour_band",
            orientation="h",
            barmode="group",
            title="Contribution margin per order",
            color_discrete_map={
                "Day": "#34D399",
                "Night": "#FB7185"
            },
            labels={
                "margin_per_order": "Margin / order (₹)"
            }
        )

        show_chart(fig)

    st.dataframe(
        city_summary.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("City-level drill-down")

    selected_city = st.selectbox(
        "Select city to investigate",
        sorted(filtered["city"].unique()),
        key="drilldown_city"
    )

    drill = filtered[
        filtered["city"] == selected_city
    ]

    drill_orders = int(drill["orders"].sum())

    drill_margin = drill["contribution_margin"].sum()

    drill_weekly = aggregate(
        drill, ["week", "hour_band"]
    )

    a, b, c = st.columns(3)

    with a:
        kpi(
            "City orders",
            f"{drill_orders:,}"
        )

    with b:
        kpi(
            "City contribution",
            money(drill_margin),
            color=(
                "#34D399"
                if drill_margin >= 0
                else "#FB7185"
            )
        )

    with c:
        kpi(
            "City margin per order",
            money(divide(drill_margin, drill_orders))
        )

    fig = px.line(
        drill_weekly,
        x="week",
        y="margin_per_order",
        color="hour_band",
        markers=True,
        title=f"{selected_city}: weekly profitability",
        labels={
            "margin_per_order": "Margin / order (₹)",
            "week": "Week"
        }
    )

    show_chart(fig)

    st.dataframe(
        drill_weekly.round(2),
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# TAB 4: EXPERIMENT ANALYSIS
# ==========================================

with experiment_tab:

    st.subheader("Free-delivery experiment")

    st.caption(
        "Full assigned population. "
        "Independent of operational filters."
    )

    a, b, c = st.columns(3)

    with a:
        kpi(
            "Frequency lift",
            f"+{inc['relative_order_lift_pct']:.2f}%",
            "Intention-to-treat estimate",
            "#34D399"
        )

    with b:
        kpi(
            "95% lift confidence interval",
            (
                f"{inc['lift_ci_lower']:.2f}%"
                f" – {inc['lift_ci_upper']:.2f}%"
            )
        )

    with c:
        kpi(
            "Incremental contribution",
            money(inc["estimated_incremental_margin"]),
            color="#FB7185"
        )

    fig = px.line(
        weekly,
        x="week",
        y="lift_pct",
        markers=True,
        title="Weekly novelty effect",
        color_discrete_sequence=["#818CF8"],
        labels={
            "week": "Week since launch",
            "lift_pct": "Relative frequency lift (%)"
        }
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="#FB7185"
    )

    fig.update_xaxes(dtick=1)

    show_chart(fig, 400)

    st.caption(
        "The observed lift declines from approximately "
        "36.57% in week one to zero in week eight. "
        "This is descriptive evidence of novelty decay, "
        "not a formal test of a time interaction."
    )

    left, right = st.columns(2)

    with left:

        fig = px.bar(
            experiment,
            x="experiment_group",
            y="orders_per_user",
            color="experiment_group",
            title="Night orders per assigned user",
            color_discrete_sequence=[
                "#64748B",
                "#818CF8"
            ]
        )

        show_chart(fig)

    with right:

        fig = px.bar(
            experiment,
            x="experiment_group",
            y="margin_per_order",
            color="experiment_group",
            title="Contribution margin per order",
            color_discrete_sequence=[
                "#64748B",
                "#FB7185"
            ]
        )

        show_chart(fig)

    st.subheader("Statistical significance")

    selected_metric = st.selectbox(
        "Select experiment metric",
        significance["metric"].tolist()
    )

    result = significance[
        significance["metric"] == selected_metric
    ].iloc[0]

    difference = float(result["difference"])
    lower = float(result["ci_lower"])
    upper = float(result["ci_upper"])

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=[difference],
            y=["Treatment − Control"],
            mode="markers",
            marker=dict(
                size=14,
                color="#818CF8"
            ),
            error_x=dict(
                type="data",
                symmetric=False,
                array=[max(0, upper - difference)],
                arrayminus=[max(0, difference - lower)],
                thickness=3,
                width=8,
                color="#A5B4FC"
            )
        )
    )

    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color="#FB7185"
    )

    fig.update_layout(
        title=f"95% confidence interval: {selected_metric}",
        xaxis_title="Treatment minus control (metric units)",
        showlegend=False
    )

    show_chart(fig, 260)

    p = float(result["p_value"])

    st.write(
        "P-value:",
        "< 0.000001 (rounded in source)"
        if p == 0 else f"{p:.6f}"
    )

    if p < 0.05:
        st.success(
            "Statistically significant at the 5% level."
        )
    else:
        st.info(
            "Not statistically significant "
            "at the 5% level."
        )

    st.caption(
        "Confidence intervals and p-values are "
        "reported without multiple-testing adjustment."
    )

    st.dataframe(
        significance,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Experiment group summary")

    st.dataframe(
        experiment.round(4),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Randomisation checks")

    st.dataframe(
        randomisation.round(6),
        use_container_width=True,
        hide_index=True
    )

    st.dataframe(
        balance.round(6),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "No sample ratio mismatch was detected. "
        "Observed pre-launch characteristics "
        "are consistent with balanced assignment."
    )

# ==========================================
# TAB 5: CUSTOMER BEHAVIOUR
# ==========================================

with customer_tab:

    st.subheader("Customer behaviour and service quality")

    customer_count = int(repeat_row["customers"])

    repeat_count = int(
        repeat_row["repeat_customers"]
    )

    refund_rate = 100 * divide(
        filtered["refunds"].sum(),
        gross_gmv
    )

    a, b, c = st.columns(3)

    with a:
        kpi(
            "Unique customers",
            f"{customer_count:,}"
        )

    with b:
        kpi(
            "Repeat customers",
            f"{repeat_count:,}"
        )

    with c:
        kpi(
            "Refunded GMV rate",
            percent(refund_rate)
        )

    left, right = st.columns(2)

    with left:

        customer_mix = pd.DataFrame({
            "Customer type": [
                "Repeat customers",
                "Single-order customers"
            ],
            "Customers": [
                repeat_count,
                customer_count - repeat_count
            ]
        })

        fig = px.pie(
            customer_mix,
            names="Customer type",
            values="Customers",
            hole=0.7,
            title="Customer repeat behaviour",
            color_discrete_sequence=[
                "#818CF8",
                "#334155"
            ]
        )

        show_chart(fig)

    with right:

        fig = px.bar(
            city_summary,
            x="city",
            y="on_time_pct",
            color="hour_band",
            barmode="group",
            title="On-time delivery by city",
            labels={
                "on_time_pct": "On-time delivery (%)"
            }
        )

        fig.update_yaxes(range=[0, 100])

        show_chart(fig)

    fig = px.line(
        weekly_summary,
        x="week",
        y="aov",
        markers=True,
        title="Weekly average order value",
        labels={
            "aov": "Average order value (₹)",
            "week": "Week"
        },
        color_discrete_sequence=["#38BDF8"]
    )

    show_chart(fig)

    st.caption(
        "Repeat rate is the percentage of unique "
        "customers placing at least two delivered orders "
        "within the selected filters. It is not a "
        "cohort retention or causal habit metric."
    )

# ==========================================
# TAB 6: DATA QUALITY
# ==========================================

with quality_tab:

    st.subheader("Data quality and analytical integrity")

    st.caption(
        "Full dataset audit — "
        "independent of operational filters."
    )

    a, b, c = st.columns(3)

    with a:
        kpi(
            "Raw transaction rows",
            "340,249"
        )

    with b:
        kpi(
            "Duplicates removed",
            "3,702"
        )

    with c:
        kpi(
            "Clean delivered orders",
            "316,981"
        )

    fig = go.Figure(
        go.Waterfall(
            measure=[
                "absolute",
                "relative",
                "relative",
                "relative",
                "relative",
                "total"
            ],
            x=[
                "Raw rows",
                "Duplicates",
                "Test orders",
                "Refund rows",
                "Cancelled",
                "Delivered"
            ],
            y=[
                340249,
                -3702,
                -900,
                -10005,
                -8661,
                0
            ],
            decreasing={
                "marker": {"color": "#FB7185"}
            },
            totals={
                "marker": {"color": "#818CF8"}
            },
            connector={
                "line": {"color": "#64748B"}
            }
        )
    )

    fig.update_layout(
        title="Raw-to-clean delivered order reconciliation",
        yaxis_title="Rows"
    )

    show_chart(fig, 420)

    st.caption(
        "Refund rows are excluded from delivered-order "
        "counts but retained in financial reconciliation."
    )

    st.subheader("Complete cleaning audit")

    st.dataframe(
        audit,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Store operating cost reconciliation")

    store_validation = pd.DataFrame({
        "Metric": [
            "Operating nights",
            "Night-enabled stores",
            "Store-nights",
            "Cost per store-night (₹)",
            "Expected store cost (₹)",
            "Actual store cost (₹)",
            "Zero-order store-nights"
        ],
        "Value": [
            56,
            16,
            896,
            2300,
            2060800,
            metrics["store_cost"].sum(),
            0
        ]
    })

    st.dataframe(
        store_validation.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("AI verification and correction")

    st.markdown("""
    **Issue 1 — Incomplete city mapping**

    Initial AI-assisted cleaning missed BLR and Hyd
    aliases. Inspection of unique city values identified
    the issue, and the mapping was corrected.

    **Issue 2 — Incorrect observation boundary**

    The initial operating calendar extended to
    23 November because late refund transactions were
    mistaken for an additional operating day.

    Manual verification established that delivered and
    cancelled orders ended on 22 November. Removing
    the additional night corrected ₹36,800 of excess
    operating costs.

    **Public data protection**

    The dashboard uses aggregate financial metrics
    and precomputed repeat rates. Individual customer
    identifiers are not exported to the public tables.
    """)

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Zippto Night Owl Intelligence | "
    "India AI Open 2026 | "
    "Data Analyst (Gen AI) | "
    "Aggregated analytical dashboard"
)
