import pandas as pd
import streamlit as st
import db as db
from config import TTL

# Cached functions wrappers
get_locations = st.cache_data(ttl=TTL)(db.read_available_locations)
get_compounds = st.cache_data(ttl=TTL)(db.read_available_compounds)
get_data = st.cache_data(ttl=TTL)(db.read_selected_compound)





# def get_data(selection):
#     # TODO: replace with your own query
#     return pd.DataFrame({
#         "ts": pd.to_datetime(["2026-01-01", "2026-01-08", "2026-01-15"]),
#         "value": [1.2, 1.8, 1.5],
#     })






st.title("Metalen gemeten in water")
st.text("This is a description")

st.subheader("Select location or metal of interest")
col1, col2 = st.columns(2)


compounds = get_compounds()
default = compounds.index("Cu") if "Cu" in compounds else 0

with col1:
    metal = st.selectbox("Metal", compounds, index=default)


with col2:
    location = st.selectbox(
    "Location",
    get_locations(),
    index=None,
    placeholder="All locations",
)



df = get_data(metal)
ph = df[df["grootheid"]=="pH"]

st.subheader("pH per location")

if location is not None:
     ph = ph[ph["location"] == location]

if ph.empty:
    st.info("No pH data for this selection.")

for location, subset in ph.groupby("location"):
      
    st.markdown(f"**{location}**")
    data = subset.rename(columns={"value": "pH", "ts":"Time" })
    st.scatter_chart(data, x="Time", y="pH", color="#2a9d8f")