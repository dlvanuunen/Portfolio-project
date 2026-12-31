
import streamlit as st

st.secrets.load_if_toml_exists()
import pipeline.db as db

TTL = 600  # seconds



# Cached functions wrappers
get_locations = st.cache_data(ttl=TTL)(db.read_available_locations)
get_compounds = st.cache_data(ttl=TTL)(db.read_available_compounds)
get_data = st.cache_data(ttl=TTL)(db.read_selected_data)




st.title("Metalen measured in water")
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

col3, col4 = st.columns(2)

with col3:
    view = st.radio("Fraction", ["Both", "Total", "Dissolved"], horizontal=True)

with col4:
    st.markdown(
        "<div style='font-family:\"Source Sans\", sans-serif; font-weight:400; "
        "line-height:1.6; font-size:0.925rem'>"
        "<div style='margin-bottom:0.625rem'>Legend</div>"
        "<span style='color:#0088ff'>■</span> Dissolved &nbsp; "
        "<span style='color:#ff7700'>■</span> Total"
        "</div>",
        unsafe_allow_html=True,
    )

df = get_data(metal, location=location)

if df.empty:
    st.warning("No data for this selection.", icon="⚠️")

for name, subset in df.groupby("location"):
    st.subheader(name)
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**pH**")
        ph = subset[subset["grootheid"] == "pH"]
        if ph.empty:
            st.warning("No pH data available.", icon="⚠️")
        else:
            st.scatter_chart(ph, x="ts", y="value",
                             x_label="Time", y_label="pH", color="#d43255")

    with col2:
        st.markdown(f"**{metal}**")
        data = subset[subset["parameter"] == metal]

        dissolved = data["hoedanigheid"].str.contains("na filtratie", case=False, na=False)
        data["color"] = dissolved.map({True: "#0088ff", False: "#ff7700"})
        if view != "Both":
            data = data[dissolved == (view == "Dissolved")]

        if data.empty:
            st.info(f"No {metal} data.")
        else:
            st.bar_chart(
                data.sort_values("color", ascending=False),  # blue drawn on top
                x="ts", y="value", color="color", stack="layered",
                x_label="Time", y_label=f"{metal} ({data['unit'].iloc[0]})",
            )