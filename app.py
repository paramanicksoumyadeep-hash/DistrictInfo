import streamlit as st
import pandas as pd
import altair as alt
import os

st.set_page_config(page_title="District Split Linking Tool", layout="wide")
st.title("District Boundary Linking & Governance Data Tool")

os.makedirs("data", exist_ok=True)

if "final_df" not in st.session_state:
    st.session_state.final_df = None

st.header("1. District Split Information")

old_district = st.text_input("Pre-split District Name")

num_splits = st.number_input(
    "Number of Post-split Districts",
    min_value=2,
    max_value=4,
    step=1
)

new_districts = []
weights = []

for i in range(num_splits):
    col1, col2 = st.columns(2)
    with col1:
        new_districts.append(
            st.text_input(f"Post-split District {i+1} Name")
        )
    with col2:
        weights.append(
            st.number_input(
                f"Weight for District {i+1}",
                min_value=0.0,
                max_value=1.0,
                step=0.01
            )
        )

st.header("2. Enter Pre-split District Data")

years = st.multiselect("Select Years", list(range(2000, 2025)))
pre_data = []

for year in years:
    with st.expander(f"Year {year}"):
        pop = st.number_input(f"Population {year}", key=f"p{year}")
        lit = st.number_input(f"Literacy Rate {year}", key=f"l{year}")
        agri = st.number_input(f"Agricultural Output {year}", key=f"a{year}")
        gdp = st.number_input(f"GDP per Capita {year}", key=f"g{year}")
        pre_data.append([old_district, year, pop, lit, agri, gdp])

if st.button("Compare & Generate Panel"):

    pre_df = pd.DataFrame(
        pre_data,
        columns=[
            "district",
            "year",
            "population",
            "literacy_rate",
            "agri_output",
            "gdp_per_capita"
        ]
    )

    mapping_df = pd.DataFrame({
        "old_district": [old_district] * num_splits,
        "new_district": new_districts,
        "weight": weights
    })

    linked_rows = []

    for _, row in pre_df.iterrows():
        for _, m in mapping_df.iterrows():
            linked_rows.append([
                m["new_district"],
                row["year"],
                row["population"] * m["weight"],
                row["literacy_rate"],
                row["agri_output"] * m["weight"],
                row["gdp_per_capita"] * m["weight"],
                num_splits
            ])

    final_df = pd.DataFrame(
        linked_rows,
        columns=[
            "district",
            "year",
            "population",
            "literacy_rate",
            "agri_output",
            "gdp_per_capita",
            "num_post_split_districts"
        ]
    )

    st.session_state.final_df = final_df

    pre_df.to_csv("data/district_pre_split.csv", index=False)
    mapping_df.to_csv("data/district_mapping.csv", index=False)
    final_df.to_csv("data/district_final_panel.csv", index=False)

    st.success("Final panel generated and saved!")

if st.session_state.final_df is not None:

    final_df = st.session_state.final_df

    st.header("3. District Comparison")

    metric = st.selectbox(
        "Select Metric",
        ["literacy_rate", "agri_output", "gdp_per_capita"]
    )

    d1, d2 = st.columns(2)

    with d1:
        district_a = st.selectbox(
            "Select District A",
            final_df["district"].unique()
        )

    with d2:
        district_b = st.selectbox(
            "Select District B",
            final_df["district"].unique()
        )

    compare_df = final_df[
        final_df["district"].isin([district_a, district_b])
    ]

    line_chart = alt.Chart(compare_df).mark_line(point=True).encode(
        x="year:O",
        y=metric,
        color="district"
    ).properties(width=700, height=400)

    bar_chart = alt.Chart(compare_df).mark_bar().encode(
        x="district",
        y=metric,
        color="district"
    ).properties(width=700, height=400)

    st.altair_chart(line_chart)
    st.altair_chart(bar_chart)

    st.header("Compared Data")
    st.dataframe(compare_df)