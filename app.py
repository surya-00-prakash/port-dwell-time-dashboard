"""Port dwell-time dashboard for Indian container ports.

Data: NLDS Logistics Data Bank financial-year analytics reports (FY2024-25, FY2025-26),
with port-wise import/export dwell times for FY2022-23 to FY2025-26.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_DIR = Path(__file__).parent / "data"
DWELL_THRESHOLD_HOURS = 61.6  # threshold used in the NLDS benchmarking charts for FY2025-26

st.set_page_config(page_title="Port Dwell-Time Dashboard", layout="wide")


@st.cache_data
def load_data():
    dwell = pd.read_csv(DATA_DIR / "port_dwell_time_fy.csv")
    share = pd.read_csv(DATA_DIR / "container_share.csv")
    kpis = pd.read_csv(DATA_DIR / "pan_india_kpis.csv")
    return dwell, share, kpis


dwell, share, kpis = load_data()
years = sorted(dwell["fiscal_year"].unique())
latest = years[-1]

st.title("Port Dwell-Time Dashboard")
st.caption(
    "Average container dwell time at Indian ports, by fiscal year (April to March). "
    "Source: NLDS Logistics Data Bank financial-year analytics reports."
)

# Sidebar filters
st.sidebar.header("Filters")
cycle = st.sidebar.radio("Cycle", ["Import", "Export"], horizontal=True)
regions = st.sidebar.multiselect(
    "Region", ["Western", "Southern", "Eastern"], default=["Western", "Southern", "Eastern"]
)
ports_available = sorted(dwell.loc[dwell["region"].isin(regions), "port"].unique())
ports = st.sidebar.multiselect("Ports", ports_available, default=ports_available)
compare_year = st.sidebar.selectbox("Compare year", years, index=len(years) - 1)

filtered = dwell[
    (dwell["cycle"] == cycle) & (dwell["port"].isin(ports)) & (dwell["region"].isin(regions))
]

# KPI row
kpi_row = kpis.set_index("fiscal_year").loc[latest]
dwell_col = "import_dwell_hours" if cycle == "Import" else "export_dwell_hours"
containers_col = "import_containers_lakh" if cycle == "Import" else "export_containers_lakh"
prev_year = years[-2]
prev_kpi = kpis.set_index("fiscal_year").loc[prev_year]

c1, c2, c3 = st.columns(3)
c1.metric(
    f"PAN India {cycle.lower()} dwell ({latest})",
    f"{kpi_row[dwell_col]:.1f} h",
    f"{kpi_row[dwell_col] - prev_kpi[dwell_col]:+.1f} h vs {prev_year}",
    delta_color="inverse",
)
c2.metric(
    f"PAN India {cycle.lower()} containers ({latest})",
    f"{kpi_row[containers_col]:.2f} lakh boxes",
    f"{kpi_row[containers_col] - prev_kpi[containers_col]:+.2f} lakh vs {prev_year}",
)
c3.metric(
    f"Ports shown",
    f"{len(ports)}",
    f"{len(regions)} region(s) selected",
    delta_color="off",
)

if filtered.empty:
    st.warning("No data for the selected filters.")
    st.stop()

# Trend chart
st.subheader(f"{cycle} dwell time trend by port")
trend = px.line(
    filtered,
    x="fiscal_year",
    y="dwell_hours",
    color="port",
    markers=True,
    labels={"fiscal_year": "Fiscal year", "dwell_hours": "Dwell time (hours)", "port": "Port"},
)
trend.add_hline(
    y=DWELL_THRESHOLD_HOURS,
    line_dash="dash",
    annotation_text=f"Benchmark {DWELL_THRESHOLD_HOURS} h",
)
trend.update_layout(height=420, legend_title_text="Port")
st.plotly_chart(trend, width="stretch")

# Comparison bar chart for the selected year
st.subheader(f"Ports ranked by {cycle.lower()} dwell time, {compare_year}")
bars = filtered[filtered["fiscal_year"] == compare_year].dropna(subset=["dwell_hours"])
if bars.empty:
    st.info(f"No {cycle.lower()} dwell data for {compare_year} with these filters.")
else:
    bars = bars.sort_values("dwell_hours")
    bar = px.bar(
        bars,
        x="dwell_hours",
        y="port",
        color="region",
        orientation="h",
        text=bars["dwell_hours"].map(lambda v: f"{v:.1f}"),
        labels={"dwell_hours": "Dwell time (hours)", "port": ""},
    )
    bar.add_vline(x=DWELL_THRESHOLD_HOURS, line_dash="dash")
    bar.update_layout(height=max(320, 28 * len(bars) + 120), legend_title_text="Region")
    st.plotly_chart(bar, width="stretch")

# Container share table
st.subheader("Share of national container count")
share_view = share[(share["cycle"] == cycle) & (share["port"].isin(ports))]
if share_view.empty:
    st.info("No share data for the selected ports.")
else:
    pivot = share_view.pivot_table(
        index="port", columns="fiscal_year", values="share_pct", aggfunc="first"
    ).reset_index()
    st.dataframe(pivot, width="stretch", hide_index=True)

# Data table and download
st.subheader("Data")
table = filtered.pivot_table(
    index=["region", "port"], columns="fiscal_year", values="dwell_hours", aggfunc="first"
).reset_index()
st.dataframe(table, width="stretch", hide_index=True)
st.download_button(
    "Download filtered data (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name=f"port_dwell_{cycle.lower()}.csv",
    mime="text/csv",
)

notes = filtered.loc[filtered["note"].notna(), ["port", "fiscal_year", "note"]].drop_duplicates()
if not notes.empty:
    st.caption("Notes: " + "; ".join(
        f"{r.port} {r.fiscal_year}: {r.note}" for r in notes.itertuples()
    ))

st.caption(
    "Container share and PAN India totals come from the report pie charts and KPI tables. "
    "Units differ between reports (TEU in calendar-year reports, boxes in financial-year reports)."
)
