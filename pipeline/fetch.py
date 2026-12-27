import rws_waterinfo as rw
from pathlib import Path
import pandas as pd

from utils import distance_km, get_compound_list
from config import START_COORDINATES, SEARCH_DISTANCE, DATA_START_DATE, DATA_END_DATE
from db import insert_rows, count_measurements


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
    catalog = rw.get_catalog()
    catalog.to_csv(CATALOG_FILE, index=False)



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

    ph_single_metal = ph_and_metals[(ph_and_metals["Parameter.Code"]==selected_metal) | (ph_and_metals["Grootheid.Code"]=="pH") ]
    return ph_single_metal




# Removed hoedanigheid.code from params
def get_measurements(series):
    params = [
        {
            "locatie_code": r["Code"],
            "compartiment_code": r["Compartiment.Code"],
            "grootheid_code": r["Grootheid.Code"],
            "parameter_code": r["Parameter.Code"],
            "eenheid_code": r["Eenheid.Code"],
            "start_date": DATA_START_DATE,
            "end_date": DATA_END_DATE,
            "proces_type": "meting",
        }
        for _, r in series.iterrows()
    ]
    return rw.get_data(params=params, return_df=True)

def to_rows(data):
    cols = [
        "Code",            
        "Grootheid.Code",       
        "Parameter.Code","Parameter.Omschrijving",
        "Parameter_Wat_Omschrijving",
        "Hoedanigheid.Omschrijving",    
        "Eenheid.Code",         
        "Tijdstip",        
        "Meetwaarde.Waarde_Alfanumeriek", 
        "Meetwaarde.Waarde_Numeriek"

    ]
    df = data[cols].copy()
    df["Tijdstip"] = pd.to_datetime(df["Tijdstip"], utc=True)
    df["Meetwaarde.Waarde_Numeriek"] = pd.to_numeric(
        df["Meetwaarde.Waarde_Numeriek"], errors="coerce")
    df["Parameter.Code"] = df["Parameter.Code"].fillna("")
    df["Hoedanigheid.Omschrijving"] = df["Hoedanigheid.Omschrijving"].fillna("")
    df = df.astype(object).where(df.notna(), None)
    return list(df.itertuples(index=False, name=None))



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
    df_single_metal = filter_single_metal(ph_and_metals, selected_metal_code)
    print(df_single_metal["Grootheid.Code"].value_counts())

    print(df_single_metal.head(10))

    df = get_measurements(df_single_metal)
    print(df.head(5))
    df.to_csv("./pipeline/data/test_results.csv", sep ='\t')

    rows = to_rows(df)
    print(count_measurements())   # expect 10
    insert_rows(rows)
    print(count_measurements())   # still 10
    







# 
# Connect to postgres docker db
# Store into db.

# Test reading out from db.
# QUery data and display trough: streamlit or flask or fastapi?





    # print(catalog_selected_measurements.head(10))
    # params = get_data(catalog_selected_measurements)