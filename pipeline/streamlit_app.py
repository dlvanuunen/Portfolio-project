import pandas as pd
import streamlit as st
import db as db
from config import TTL

# Cached functions wrappers
get_locations = st.cache_data(ttl=TTL)(db.read_available_locations)
get_compounds = st.cache_data(ttl=TTL)(db.read_available_compounds)
get_data = st.cache_data(ttl=TTL)(db.read_selected_data)




st.title("Metalen gemeten in water")
st.text("This is a description")

st.subheader("Select location or metal of interest")
col1, col2 = st.columns(2)

# Get compounds from DB
compounds = get_compounds()
default = compounds.index("Cu") if "Cu" in compounds else 0

# Selectboxes (and get available locations from DB)
with col1:
    metal = st.selectbox("Metal", compounds, index=default)

with col2:
    location = st.selectbox("Location", get_locations(), index=None,
                            placeholder="All locations")

df = get_data(metal, location=location)

if df.empty:
    st.info("No data for this selection.")

for name, subset in df.groupby("location"):
    st.subheader(name)
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**pH**")
        ph = subset[subset["grootheid"] == "pH"]
        if ph.empty:
            st.info("No pH data.")
        else:
            st.scatter_chart(ph, x="ts", y="value",
                             x_label="Time", y_label="pH", color="#2a9d8f")

    with col2:
        st.markdown(f"**{metal}**")
        metal_data = subset[subset["parameter"] == metal]
        if metal_data.empty:
            st.info(f"No {metal} data.")
        else:
            unit = metal_data["unit"].iloc[0]
            st.scatter_chart(metal_data, x="ts", y="value",
                             x_label="Time", y_label=f"{metal} ({unit})", color="#9d752a")