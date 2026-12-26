# Where Are Nigeria's Roads Most Deadly?
# A one-page Streamlit dashboard by Isah Abdulmalik.

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------
# PAGE SETUP
# This sets the browser tab title. It must be the first Streamlit command.
# ---------------------------------------------------------------
st.set_page_config(
    page_title="Where Are Nigeria's Roads Most Deadly?",
    layout="wide",
)

# One main colour (teal) for every chart, so the page looks consistent.
MAIN_COLOUR = "#0F766E"

# Hide Plotly's toolbar, which covers the chart on small phone screens.
CHART_CONFIG = {"displayModeBar": False}

# ---------------------------------------------------------------
# SECTION 1A: LOAD THE DATA
# We read the CSV and put the quarters in time order.
# The original CSV file is only read, never changed.
# ---------------------------------------------------------------

# Look for the CSV in the same folder as this app.py file,
# so the app works on any computer and on Streamlit Community Cloud.
DATA_FILE = Path(__file__).parent / "Nigerian_Road_Traffic_Crashes_2020_2024.csv"


def quarter_sort_key(quarter):
    """Turn 'Q4 2020' into (2020, 4), so that sorting follows time."""
    quarter_part, year_part = quarter.split()
    return int(year_part), int(quarter_part[1])


# cache_data remembers the result, so the file is not read again on every click.
@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)

    # Sorted as plain text, 'Q1 2024' would come before 'Q4 2020'.
    # An ordered category tells pandas the correct time order.
    quarters_in_order = sorted(data["Quarter"].unique(), key=quarter_sort_key)
    data["Quarter"] = pd.Categorical(
        data["Quarter"], categories=quarters_in_order, ordered=True
    )
    return data


# 'crashes' is the full dataset: every state and every quarter.
crashes = load_data()

# ---------------------------------------------------------------
# SECTION 1B: TITLE AND INTRODUCTION
# This tells the visitor what the page is about in one sentence.
# ---------------------------------------------------------------
st.title("Where Are Nigeria's Roads Most Deadly?")
st.write(
    "This dashboard explores reported road traffic crashes, injuries and deaths "
    "in Nigeria's 36 states and the FCT, from Q4 2020 to Q1 2024."
)

# ---------------------------------------------------------------
# CHART HELPER
# Both bar charts look the same, so one function draws them.
# ---------------------------------------------------------------
def make_bar_chart(data, column, axis_title, number_format):
    """Draw a horizontal bar chart of the 10 states with the highest values."""
    # Plotly draws the first row at the bottom, so we sort from small to large
    # to put the highest state at the top.
    top_10 = data.nlargest(10, column).sort_values(column)

    chart = px.bar(
        top_10,
        x=column,
        y="State",
        orientation="h",
        labels={column: axis_title},
        color_discrete_sequence=[MAIN_COLOUR],
    )
    chart.update_traces(
        texttemplate="%{x:" + number_format + "}",  # the number beside each bar
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>" + axis_title + ": %{x:" + number_format + "}<extra></extra>",
    )
    chart.update_xaxes(rangemode="tozero", tickformat=",", fixedrange=True)
    chart.update_yaxes(title="", fixedrange=True)  # state names need no axis title
    chart.update_layout(
        height=420, bargap=0.3, margin={"l": 10, "r": 40, "t": 20, "b": 10}
    )
    return chart


# ---------------------------------------------------------------
# SECTION 2A: SIDEBAR FILTERS
# Visitors choose the states and quarters they want to see.
# Everything is selected at the start.
# ---------------------------------------------------------------
all_states = sorted(crashes["State"].unique())
all_quarters = list(crashes["Quarter"].cat.categories)  # already in time order

st.sidebar.header("Filters")
st.sidebar.caption(
    "Everything is selected at the start. To look at just a few, "
    "clear the box, then pick the ones you want."
)
selected_states = st.sidebar.multiselect("State", all_states, default=all_states)
selected_quarters = st.sidebar.multiselect(
    "Quarter", all_quarters, default=all_quarters
)

# ---------------------------------------------------------------
# SECTION 2B: APPLY THE FILTERS
# Keep only the rows that match BOTH filters.
# 'filtered' is a new table, so the full 'crashes' table stays the same.
# ---------------------------------------------------------------
state_matches = crashes["State"].isin(selected_states)
quarter_matches = crashes["Quarter"].isin(selected_quarters)
filtered = crashes[state_matches & quarter_matches]

# If a filter is empty there is nothing to show, so we explain what to do.
if filtered.empty:
    st.info(
        "There is nothing to show yet. Please choose at least one state "
        "and one quarter in the sidebar."
    )
else:
    st.caption(
        f"Showing {len(selected_states)} of {len(all_states)} states and "
        f"{len(selected_quarters)} of {len(all_quarters)} quarters."
    )

    # -----------------------------------------------------------
    # SECTION 3: SUMMARY CARDS
    # Four headline numbers for the chosen states and quarters.
    # This code is indented under 'else', so it only runs when
    # there is data to show. That also prevents division by zero.
    # -----------------------------------------------------------
    total_crashes = filtered["Total_Crashes"].sum()
    total_injured = filtered["Num_Injured"].sum()
    total_killed = filtered["Num_Killed"].sum()

    # Add up the totals first, then divide. We never average quarterly rates.
    deaths_per_100 = total_killed / total_crashes * 100

    # Four cards side by side. On a phone, Streamlit stacks them.
    card1, card2, card3, card4 = st.columns(4)
    card1.metric("Reported crashes", f"{total_crashes:,}", border=True)
    card2.metric("People injured", f"{total_injured:,}", border=True)
    card3.metric("People killed", f"{total_killed:,}", border=True)
    card4.metric("Deaths per 100 crashes", f"{deaths_per_100:.1f}", border=True)

    # -----------------------------------------------------------
    # SECTION 4: LINE CHART - CRASHES PER QUARTER
    # Shows how reported crashes changed over time.
    # -----------------------------------------------------------
    st.subheader("Reported crashes per quarter")

    # Add up the crashes in each quarter, across the chosen states.
    crashes_by_quarter = filtered.groupby("Quarter", observed=True)[
        "Total_Crashes"
    ].sum()

    # Put back any quarter that was filtered out, as a blank value.
    # The line then shows a gap instead of joining quarters that are far apart.
    crashes_by_quarter = crashes_by_quarter.reindex(all_quarters).reset_index()

    line_chart = px.line(
        crashes_by_quarter,
        x="Quarter",
        y="Total_Crashes",
        markers=True,
        labels={"Total_Crashes": "Reported crashes"},
        category_orders={"Quarter": all_quarters},
        color_discrete_sequence=[MAIN_COLOUR],
    )
    line_chart.update_traces(
        line_width=2,
        marker_size=8,
        hovertemplate="%{x}<br>%{y:,} reported crashes<extra></extra>",
    )
    # Start the y-axis at zero, so that small changes do not look dramatic.
    # fixedrange stops the chart from zooming by accident when scrolling on a phone.
    line_chart.update_yaxes(rangemode="tozero", tickformat=",", fixedrange=True)
    # Always show all 14 quarters (positions 0 to 13), with a little space each side.
    line_chart.update_xaxes(range=[-0.5, len(all_quarters) - 0.5], fixedrange=True)
    line_chart.update_layout(height=400, margin={"l": 10, "r": 10, "t": 20, "b": 10})

    st.plotly_chart(line_chart, config=CHART_CONFIG)

    # -----------------------------------------------------------
    # SECTION 5: BAR CHARTS - THE STATES WITH THE HIGHEST FIGURES
    # The first chart counts deaths. The second shows how deadly the
    # reported crashes were, whatever the number of crashes.
    # -----------------------------------------------------------

    # One row per state, with its totals for the chosen quarters.
    state_totals = filtered.groupby("State", as_index=False)[
        ["Total_Crashes", "Num_Killed"]
    ].sum()

    # The same rule as the summary card: totals first, then divide.
    state_totals["Deaths_Per_100"] = (
        state_totals["Num_Killed"] / state_totals["Total_Crashes"] * 100
    )

    # Two charts side by side. On a phone, they stack.
    left, right = st.columns(2)

    with left:
        st.subheader("Top 10: most deaths")
        deaths_chart = make_bar_chart(
            state_totals, "Num_Killed", "People killed", ",.0f"
        )
        st.plotly_chart(deaths_chart, config=CHART_CONFIG)

    with right:
        st.subheader("Top 10: deaths per 100 crashes")
        rate_chart = make_bar_chart(
            state_totals, "Deaths_Per_100", "Deaths per 100 crashes", ".1f"
        )
        st.plotly_chart(rate_chart, config=CHART_CONFIG)

    st.caption(
        "A rate above 100 is possible, because one crash can kill several people. "
        "Rates based on only a few crashes can change a lot, so read them with care."
    )

    # -----------------------------------------------------------
    # SECTION 6: SCATTER PLOT - CRASHES AGAINST DEATHS
    # Each dot is one state. Dots further right have more crashes,
    # and dots higher up have more deaths.
    # -----------------------------------------------------------
    st.subheader("Do states with more crashes also have more deaths?")

    # Naming all 37 dots would be too crowded, so we only name the states
    # with the most crashes and the most deaths. The rest show on hover.
    most_crashes = state_totals["Total_Crashes"].max()
    most_deaths = state_totals["Num_Killed"].max()
    is_highest = (state_totals["Total_Crashes"] == most_crashes) | (
        state_totals["Num_Killed"] == most_deaths
    )
    # Keep the name where is_highest is True, and use blank text elsewhere.
    state_totals["Label"] = state_totals["State"].where(is_highest, "")

    scatter_chart = px.scatter(
        state_totals,
        x="Total_Crashes",
        y="Num_Killed",
        text="Label",
        custom_data=["State"],
        labels={"Total_Crashes": "Reported crashes", "Num_Killed": "People killed"},
        color_discrete_sequence=[MAIN_COLOUR],
    )
    scatter_chart.update_traces(
        marker={"size": 11, "opacity": 0.75, "line": {"width": 1, "color": "white"}},
        textposition="top center",
        cliponaxis=False,
        hovertemplate="<b>%{customdata[0]}</b><br>%{x:,} reported crashes"
        "<br>%{y:,} people killed<extra></extra>",
    )
    scatter_chart.update_xaxes(rangemode="tozero", tickformat=",", fixedrange=True)
    scatter_chart.update_yaxes(rangemode="tozero", tickformat=",", fixedrange=True)
    scatter_chart.update_layout(
        height=450, margin={"l": 10, "r": 20, "t": 30, "b": 10}
    )

    st.plotly_chart(scatter_chart, config=CHART_CONFIG)
    st.caption("Each dot is one state. Hover over a dot, or tap it, to see its name.")

# ---------------------------------------------------------------
# SECTION 7A: KEY FINDINGS
# These use 'crashes' (the full dataset), not 'filtered', so they
# stay the same whatever the visitor selects in the sidebar.
# This code is not indented under 'else', so it always shows.
# ---------------------------------------------------------------
st.header("Key findings")
st.caption("All states, all quarters. These findings do not change with the filters.")

# Finding 1: compare the first and last Q1 in the data.
# Using the same quarter each time makes it a fair, like-for-like comparison.
quarter_totals = crashes.groupby("Quarter", observed=True)[
    ["Total_Crashes", "Num_Killed"]
].sum()
first_q1 = quarter_totals.loc["Q1 2021"]
last_q1 = quarter_totals.loc["Q1 2024"]

# Percentage fall = (old - new) / old * 100
crash_fall = (first_q1["Total_Crashes"] - last_q1["Total_Crashes"]) / first_q1["Total_Crashes"] * 100
death_fall = (first_q1["Num_Killed"] - last_q1["Num_Killed"]) / first_q1["Num_Killed"] * 100

# Finding 2: the state with the most deaths, and its share of all deaths.
all_state_totals = crashes.groupby("State")[["Total_Crashes", "Num_Killed"]].sum()
deadliest_state = all_state_totals["Num_Killed"].idxmax()  # idxmax gives the state's name
deadliest_deaths = all_state_totals["Num_Killed"].max()
deadliest_share = deadliest_deaths / all_state_totals["Num_Killed"].sum() * 100

# Finding 3: do crashes and deaths rise together?
# Correlation runs from -1 to 1. Close to 1 means they usually rise together.
correlation = all_state_totals["Total_Crashes"].corr(all_state_totals["Num_Killed"])
all_state_rates = all_state_totals["Num_Killed"] / all_state_totals["Total_Crashes"] * 100
busiest_state = all_state_totals["Total_Crashes"].idxmax()
highest_rate_state = all_state_rates.idxmax()

st.markdown(
    f"""
1. **Reported crashes fell more than deaths.** From Q1 2021 to Q1 2024, crashes fell
   by {crash_fall:.0f}% ({first_q1["Total_Crashes"]:,} to {last_q1["Total_Crashes"]:,}),
   but deaths fell by only {death_fall:.0f}%
   ({first_q1["Num_Killed"]:,} to {last_q1["Num_Killed"]:,}).
2. **{deadliest_state} recorded the most deaths.** {deadliest_deaths:,} people were killed
   there, about {deadliest_share:.0f}% of all the deaths reported in the country.
3. **More crashes usually means more deaths, but not always.** The two tend to rise
   together (correlation {correlation:.2f}). Yet {busiest_state}, with the most crashes, had
   {all_state_rates[busiest_state]:.1f} deaths per 100 crashes, compared with
   {all_state_rates[highest_rate_state]:.1f} in {highest_rate_state}.
"""
)

# ---------------------------------------------------------------
# SECTION 7B: DATA QUALITY NOTES
# We tell visitors about the problems we found in the source data.
# We did not correct them, because we cannot know the true values.
# ---------------------------------------------------------------
st.header("Data quality notes")
st.markdown(
    """
The crash, injury and death figures have no missing values and no duplicate rows.
However, some other columns in the source file have problems. **No chart on this page
uses the vehicle or cause columns, and we have not tried to correct them.**

- **Speeding and fatigue may be swapped, from Q3 2021 to Q3 2022.** In Q3 2021, crashes
  linked to speeding drop from 2,162 to 10, while those linked to fatigue jump from 36 to
  2,153. The pattern reverses in Q4 2022. This is suspected, not proven.
- **The number of vehicles is clearly wrong in Q3 2022.** The file lists only 221 vehicles
  for 3,412 crashes.
- **"Other factors" has 36 negative values, all in Q3 2022.** A count cannot be below zero.
"""
)

# ---------------------------------------------------------------
# SECTION 7C: LIMITATIONS
# What this data can and cannot tell us.
# ---------------------------------------------------------------
st.header("Limitations")
st.markdown(
    """
- **These are reported crashes only.** Differences between states may reflect reporting,
  traffic or population, as well as road safety.
- **2020 and 2024 have only one quarter each,** so they should not be compared as full years.
- **A rate above 100 deaths per 100 crashes is possible,** because one crash can kill several
  people. It may also mean that minor crashes are under-reported.
- **The data shows patterns, not causes.** It cannot tell us why a state's figures are high
  or low.
"""
)

# ---------------------------------------------------------------
# SECTION 8A: DOWNLOAD BUTTON
# Lets visitors save the rows they selected, with all 11 original
# columns and no corrections.
# ---------------------------------------------------------------
st.header("Download the data")
st.write(
    f"Your current selection has {len(filtered):,} rows. The file includes the vehicle "
    "and cause columns exactly as published, so please read the data quality notes first."
)
st.download_button(
    "Download filtered data (CSV)",
    data=filtered.to_csv(index=False),  # index=False leaves out pandas' row numbers
    file_name="nigeria_road_crashes_filtered.csv",
    mime="text/csv",
    disabled=filtered.empty,  # the button is switched off if there are no rows
)

# ---------------------------------------------------------------
# SECTION 8B: FOOTER
# Credits the author and the data source. The CC BY 4.0 licence
# requires us to credit the source, link the licence and say
# whether we changed anything.
# ---------------------------------------------------------------
st.divider()
st.markdown(
    """
Built by **Isah Abdulmalik** for the DeepTech_Ready / 3MTT "Festivity With Data" challenge.

**Data source:** Akinniyi Akinwande,
[Nigerian Traffic Crashes (2020-2024)](https://www.kaggle.com/datasets/akinniyiakinwande/nigerian-traffic-crashes-2020-2024),
Kaggle. **Licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The source data was not changed. The totals and rates on this page were calculated from it.
"""
)
