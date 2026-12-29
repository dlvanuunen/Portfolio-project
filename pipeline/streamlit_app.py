import pandas as pd
import streamlit as st
import db as db


# Cached functions wrappers
get_locations = st.cache_data(ttl=360)(db.read_available_locations)
get_compounds = st.cache_data(ttl=360)(db.read_available_compounds)





def get_data(selection):
    # TODO: replace with your own query
    return pd.DataFrame({
        "ts": pd.to_datetime(["2026-01-01", "2026-01-08", "2026-01-15"]),
        "value": [1.2, 1.8, 1.5],
    })




st.title("Metals in water dashboard")
st.header("Metalen gemeten in water")

st.subheader("Select location or metal of interest")
col1, col2 = st.columns(2)

with col1:
    location = st.selectbox("Location", get_locations())

with col2:
    metal = st.selectbox("Metal", get_compounds())

df = get_data(metal)

st.subheader(f"{metal} over time")
st.line_chart(df, x="ts", y="value")

st.subheader(f"{metal} per measurement")
st.bar_chart(df, x="ts", y="value")