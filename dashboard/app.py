"""Mars Weather Explorer: Curiosity rover REMS measurements."""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "mars_weather_cleaned.csv"
PRESSURE_COLOR = "#2a78d6"
TEMP_COLOR = "#eb6834"
MAX_SCATTER_POINTS = 20_000
MAX_TABLE_ROWS = 1_000

st.set_page_config(page_title="Mars Weather Explorer", page_icon="🔴", layout="wide")


@st.cache_data
def load_data(path: str, modified: float) -> pd.DataFrame:
    """Read the cleaned CSV. `modified` refreshes the cache when the file changes."""
    df = pd.read_csv(path, low_memory=False)
    missing = {"LMST", "PRESSURE", "AMBIENT_TEMP_C"} - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")

    # LMST looks like "00010M13:45:00": sol number, then local mean solar time.
    lmst = df["LMST"].astype(str).str.strip()
    df["SOL"] = pd.to_numeric(lmst.str.extract(r"^(\d+)M")[0], errors="coerce")
    df["LOCAL_HOUR"] = pd.to_numeric(lmst.str.extract(r"M(\d{2}):")[0], errors="coerce")
    for col in ("PRESSURE", "AMBIENT_TEMP_C"):
        df[col] = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan)

    df = df.dropna(subset=["SOL"])
    if df.empty:
        raise ValueError("No Sol numbers could be read from the LMST column.")
    df["SOL"] = df["SOL"].astype(int)
    return df


def fmt(value: float, unit: str, digits: int = 1) -> str:
    return "No data" if pd.isna(value) else f"{value:,.{digits}f} {unit}"


def sol_chart(data: pd.DataFrame, col: str, label: str, unit: str, color: str) -> go.Figure:
    """Mean per Sol with a min-max band. Sols without data appear as gaps."""
    stats = data.groupby("SOL")[col].agg(["mean", "min", "max", "count"])
    stats = stats.reindex(range(stats.index.min(), stats.index.max() + 1))
    rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))

    fig = go.Figure()
    # One band per unbroken run of Sols, so the shading never bridges a gap.
    has_data = stats["mean"].notna()
    runs = (has_data != has_data.shift()).cumsum()
    for _, run in stats[has_data].groupby(runs[has_data]):
        x = list(run.index)
        fig.add_trace(go.Scatter(
            x=x + x[::-1],
            y=list(run["max"]) + list(run["min"])[::-1],
            fill="toself", fillcolor=f"rgba{rgb + (0.18,)}",
            line=dict(width=0), hoverinfo="skip", showlegend=False,
        ))
    fig.add_trace(go.Scatter(
        x=stats.index, y=stats["mean"], mode="lines+markers",
        line=dict(color=color, width=2), marker=dict(size=5), connectgaps=False,
        customdata=stats[["min", "max", "count"]],
        hovertemplate=(
            f"Sol %{{x}}<br>Mean: %{{y:.1f}} {unit}<br>"
            f"Min: %{{customdata[0]:.1f}} {unit}<br>Max: %{{customdata[1]:.1f}} {unit}<br>"
            "Readings: %{customdata[2]:,}<extra></extra>"
        ),
        showlegend=False,
    ))
    fig.update_layout(
        xaxis_title="Martian Sol", yaxis_title=f"{label} ({unit})",
        height=400, margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig


def hour_chart(data: pd.DataFrame, col: str, label: str, unit: str, color: str) -> go.Figure:
    hourly = data.groupby("LOCAL_HOUR")[col].mean().reindex(range(24))
    fig = go.Figure(go.Scatter(
        x=hourly.index, y=hourly, mode="lines+markers", connectgaps=False,
        line=dict(color=color, width=2), marker=dict(size=8),
        hovertemplate=f"%{{x}}:00<br>%{{y:.1f}} {unit}<extra></extra>",
    ))
    fig.update_layout(
        xaxis=dict(title="Local Mars hour (LMST)", dtick=3, range=[-0.5, 23.5]),
        yaxis_title=f"{label} ({unit})", height=360, margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig


# ---------- Header and data ----------
st.title("🔴 Mars Weather Explorer")
st.subheader("Atmospheric Analysis of Mars")
st.caption("NASA Curiosity Rover | REMS Weather Measurements")

if not DATA_PATH.exists():
    st.error(f"Dataset not found: {DATA_PATH}")
    st.info("Place mars_weather_cleaned.csv in data/processed/ and reload this page.")
    st.stop()
try:
    mars = load_data(str(DATA_PATH), DATA_PATH.stat().st_mtime)
except ValueError as error:
    st.error(f"Could not load the dataset. {error}")
    st.stop()

# ---------- Filters ----------
st.sidebar.header("Dashboard Filters")
min_sol, max_sol = int(mars["SOL"].min()), int(mars["SOL"].max())
if min_sol < max_sol:
    low, high = st.sidebar.slider("Martian Sol range", min_sol, max_sol, (min_sol, max_sol))
else:
    low = high = min_sol
    st.sidebar.write(f"Only Sol {min_sol} is available.")
hours = st.sidebar.slider("Local time of day (hour)", 0, 23, (0, 23))

filtered = mars[mars["SOL"].between(low, high)]
if hours != (0, 23):
    filtered = filtered[filtered["LOCAL_HOUR"].between(*hours)]
if filtered.empty:
    st.warning("No measurements match these filters. Widen the Sol or hour range.")
    st.stop()

# ---------- Overview ----------
st.markdown("## Weather Overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Measurements", f"{len(filtered):,}", border=True)
c2.metric("Average Pressure", fmt(filtered["PRESSURE"].mean(), "Pa"), border=True)
c3.metric("Average Temperature", fmt(filtered["AMBIENT_TEMP_C"].mean(), "°C"), border=True)
c4.metric("Sols with Data", f"{filtered['SOL'].nunique():,}", border=True)

st.info(
    "These values describe the available observations only. Sols may be sampled at "
    "different times of day, so differences between Sols can partly reflect sampling."
)

tab_trend, tab_day, tab_relation, tab_cover, tab_data = st.tabs(
    ["Trends by Sol", "Daily cycle", "Pressure vs temperature", "Data coverage", "Records"]
)

with tab_trend:
    st.markdown("### Atmospheric pressure")
    if filtered["PRESSURE"].notna().any():
        st.plotly_chart(sol_chart(filtered, "PRESSURE", "Pressure", "Pa", PRESSURE_COLOR), width="stretch")
    else:
        st.write("No pressure readings in this selection.")
    st.markdown("### Ambient temperature")
    if filtered["AMBIENT_TEMP_C"].notna().any():
        st.plotly_chart(sol_chart(filtered, "AMBIENT_TEMP_C", "Temperature", "°C", TEMP_COLOR), width="stretch")
    else:
        st.write("No temperature readings in this selection.")
    st.caption("Line: mean per Sol. Shading: minimum to maximum. Breaks: Sols without data.")

with tab_day:
    left, right = st.columns(2)
    with left:
        st.markdown("### Pressure by local hour")
        st.plotly_chart(hour_chart(filtered, "PRESSURE", "Pressure", "Pa", PRESSURE_COLOR), width="stretch")
    with right:
        st.markdown("### Temperature by local hour")
        st.plotly_chart(hour_chart(filtered, "AMBIENT_TEMP_C", "Temperature", "°C", TEMP_COLOR), width="stretch")
    st.caption("Mean of all selected readings in each hour. Hours without data are left blank.")

with tab_relation:
    st.markdown("### Relationship between temperature and pressure")
    pairs = filtered.dropna(subset=["PRESSURE", "AMBIENT_TEMP_C"])
    if len(pairs) >= 2:
        if pairs["PRESSURE"].nunique() > 1 and pairs["AMBIENT_TEMP_C"].nunique() > 1:
            r = np.corrcoef(pairs["AMBIENT_TEMP_C"], pairs["PRESSURE"])[0, 1]
            st.metric("Pearson correlation (r)", f"{r:.3f}")
        sample = pairs.sample(min(len(pairs), MAX_SCATTER_POINTS), random_state=42)
        fig = px.scatter(
            sample, x="AMBIENT_TEMP_C", y="PRESSURE", opacity=0.45,
            color_discrete_sequence=[PRESSURE_COLOR],
            labels={"AMBIENT_TEMP_C": "Temperature (°C)", "PRESSURE": "Pressure (Pa)"},
        )
        fig.update_layout(height=480, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch")
        st.caption(
            f"Showing {len(sample):,} of {len(pairs):,} paired readings. r uses all of them. "
            "Both variables follow time of day and season, so r does not show cause."
        )
    else:
        st.write("Not enough paired readings in this selection.")

with tab_cover:
    st.markdown("### Readings per Sol")
    counts = filtered.groupby("SOL").size().rename("Readings").reset_index()
    fig = px.bar(counts, x="SOL", y="Readings", labels={"SOL": "Martian Sol"},
                 color_discrete_sequence=[PRESSURE_COLOR])
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, width="stretch")

with tab_data:
    st.markdown("### Weather measurement records")
    st.caption(f"Previewing {min(len(filtered), MAX_TABLE_ROWS):,} of {len(filtered):,} rows.")
    st.dataframe(filtered.head(MAX_TABLE_ROWS), width="stretch", hide_index=True)
    st.download_button(
        "Download filtered data (CSV)",
        data=lambda: filtered.to_csv(index=False).encode("utf-8"),
        file_name=f"mars_weather_sol_{low}_{high}.csv",
        mime="text/csv",
    )