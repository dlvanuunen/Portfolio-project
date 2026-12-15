import rws_waterinfo as rw
from pathlib import Path
import pandas as pd

from utils import distance_km, get_compound_list

from config import START_COORDINATES, SEARCH_DISTANCE

lat_start, lon_start, name_start = START_COORDINATES




CATALOG_FILE = Path("catalog_local.csv")

if CATALOG_FILE.exists():
    catalog = pd.read_csv(CATALOG_FILE, low_memory=False)
else:
    # Save locally for testing
    catalog = rw.get_catalog()
    catalog.to_csv(CATALOG_FILE, index=False)


def get_unique_locations():

    catalog_locations = catalog[[
        "Code", "Naam", "Lat", "Lon"]].drop_duplicates()
    catalog_locations[f"Afstand_{name_start}"] = distance_km(
        catalog_locations["Lat"],
        catalog_locations["Lon"],
        lat_start, lon_start)

    return catalog_locations


def filter_locations_by_distance(catalog_locations):
    selected_locations = catalog_locations[catalog_locations[f"Afstand_{name_start}"]<SEARCH_DISTANCE]
    selected_locations= selected_locations["Code"].values.tolist()
    
    return selected_locations



if __name__ == "__main__":

    print("running ingest...")
    print(lat_start, lon_start)

    locations= get_unique_locations()
    selected_locations=filter_locations_by_distance(locations)
    selected_compounds = get_compound_list()

    print(selected_locations, selected_compounds)


