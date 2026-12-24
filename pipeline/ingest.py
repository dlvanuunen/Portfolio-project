import rws_waterinfo as rw
from pathlib import Path
import pandas as pd

from utils import distance_km, get_compound_list

from config import START_COORDINATES, SEARCH_DISTANCE, DATA_START_DATE, DATA_END_DATE

lat_start, lon_start, name_start = START_COORDINATES


COLUMNS = [
    "Code", "Compartiment.Code",
    "Grootheid.Code", "Grootheid.Omschrijving",
    "Parameter.Code", "Parameter.Omschrijving",
    "Hoedanigheid.Code", "Hoedanigheid.Omschrijving",
    "Eenheid.Code",
]


CATALOG_FILE = Path("./pipeline/data/catalog_local.csv")

if CATALOG_FILE.exists():
    print("local file found")
    catalog = pd.read_csv(CATALOG_FILE, low_memory=False)
else:
    print("no local file found, getting catalog...")
    # Save locally for testing
    # catalog = rw.get_catalog()
    # catalog.to_csv(CATALOG_FILE, index=False, keep_default_na=False)



# returns dataframe of unique locations in the catalog
def get_unique_locations():

    catalog_locations = catalog[[
        "Code", "Naam", "Lat", "Lon"]].drop_duplicates(subset="Code").dropna(subset=["Lat", "Lon"])

    catalog_locations[f"Afstand_{name_start}"] = distance_km(
        catalog_locations["Lat"],
        catalog_locations["Lon"],
        lat_start, lon_start)

    return catalog_locations

# Filters the catalog dataframe by locations within distance of n km (as set in config.py)
def filter_locations_by_distance(catalog_locations):
    selected_locations = catalog_locations[
        catalog_locations[f"Afstand_{name_start}"] < SEARCH_DISTANCE]
    selected_locations = selected_locations["Code"].values.tolist()

    return selected_locations


# OlD - Basic function to filter the catalog for measurements in the selected locations concerning the chosen compounds
def filter_catalog_measurements(locations, compounds):
    filtered_catalog = catalog[
        (catalog["Code"].isin(locations)) &
        (catalog["Parameter.Code"].isin(compounds))]

    # Remove duplicate measurements codes and select only required columns
    filtered_catalog = filtered_catalog[COLUMNS].drop_duplicates()


    return filtered_catalog


# Filter by location and oppervlakte water 
def filter_ow(locations):
    df = catalog[catalog["Code"].isin(locations) & (catalog["Compartiment.Code"]=="OW")]
    return df[COLUMNS].drop_duplicates()

def filter_ph(ow):
    ph= ow[ow["Grootheid.Code"]=="pH"]
    return ph


def filter_metals(ow, compounds):
    metals = ow[ow["Parameter.Code"].isin(compounds)]
    return metals

    
def get_ph_and_metals(locations, compounds):
    ow = filter_ow(locations)
    ph = filter_ph(ow)
    metals = filter_metals(ow, compounds)

    both = set(ph["Code"]) & set(metals["Code"])
    
    ph_and_metals = pd.concat([ph, metals])
    ph_and_metals = ph_and_metals[ph_and_metals["Code"].isin(both)]
    
    return ph_and_metals


# Filter out locations for a selected metal, inlcudes pH measurements:

def filter_single_metal(ph_and_metals, selected_metal):

    ph_and_1_metal = None
    return ph_and_1_metal








def get_data(catalog_selected_measurements):
    params = []
    for _, row in catalog_selected_measurements.iterrows():
        params.append({
            "locatie_code": row["Code"],
            "compartiment_code": row["Compartiment.Code"],
            "grootheid_code": row["Grootheid.Code"],
            "parameter_code": row["Parameter.Code"],
            "hoedanigheid_code": row["Hoedanigheid.Code"],
            "eenheid_code": row["Eenheid.Code"],
            "start_date": DATA_START_DATE,
            "end_date": DATA_END_DATE,
            "proces_type": None  # Essential for chemical substances
        })

    return params


if __name__ == "__main__":

    print("running ingest...")
    # print(lat_start, lon_start)

    locations = get_unique_locations()
    selected_locations = filter_locations_by_distance(locations)
    selected_compounds = get_compound_list()

    # print(selected_locations, selected_compounds)
    # catalog_selected_measurements = filter_catalog_measurements(selected_locations, selected_compounds)
    ph_and_metals = get_ph_and_metals(selected_locations, selected_compounds)
    print(ph_and_metals)

    selected_metal_code = "Cu"
    filter_single_metal(ph_and_metals)
    
    # TO  DO:
    # Filter single metal 
# Connect to postgres docker db
# Store into db.

# Test reading out from db.
# QUery data and display trough: streamlit or flask or fastapi?





    # print(catalog_selected_measurements.head(10))
    # params = get_data(catalog_selected_measurements)