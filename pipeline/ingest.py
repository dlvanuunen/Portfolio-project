import rws_waterinfo as rw
from pathlib import Path
import pandas as pd

from utils import distance_km, get_compound_list

from config import START_COORDINATES, SEARCH_DISTANCE, DATA_START_DATE, DATA_END_DATE

lat_start, lon_start, name_start = START_COORDINATES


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

# Filters the catalog for measurements in the selected locations concerning the chosen compounds
def filter_catalog_measurements(locations, compounds):
    filtered_catalog = catalog[
        (catalog["Code"].isin(locations)) &
        (catalog["Parameter.Code"].isin(compounds))]

    # Remove duplicate measurements codes and select only required columns
    filtered_catalog = filtered_catalog[[
        "Code",
        "Compartiment.Code",
        "Grootheid.Code",
        "Parameter.Code",
        "Hoedanigheid.Code",
        "Eenheid.Code"
    ]].drop_duplicates()


    return filtered_catalog



def get_ph_and_metals(locations, compounds):

    filtered_catalog = catalog[(catalog["Code"].isin(locations))]
    filtered_catalog = filtered_catalog[[
        "Code",
        "Compartiment.Code",
        "Grootheid.Code",
        "Grootheid.Omschrijving",
        "Parameter.Code",
        "Hoedanigheid.Code",
        "Hoedanigheid.Omschrijving",
        "Eenheid.Code"
    ]].drop_duplicates()

    ow=filtered_catalog[filtered_catalog["Compartiment.Code"] == "OW"]
    
    # Locations with ph measurements
    ow_ph= ow[ow["Grootheid.Omschrijving"] == "Zuurgraad"]
    ph_loc_set = set(ow_ph["Code"])
    print(f"ow_ph: unique: {ow_ph["Code"].nunique()} \n example: {ow_ph.head(1)}" )
    print("\n \n location set of ph_ow:", ph_loc_set, "\n \n")

       
    # Locations with selected metals measurements
    ow_metals = ow[(ow["Parameter.Code"].isin(compounds))]
    metals_loc_set = set(ow_metals["Code"])
    print(f"metals unique locations: {ow_metals["Code"].nunique()} \n example: {ow_metals.head(1)}" )
    print("\n \n location set of ph_ow:", metals_loc_set, "\n \n")
    # print(f"per metal how many locations: {metals.groupby("Parameter.Code").agg(unique=("Code", "nunique"), measure_per_type=("Code", "size"))}")



    # Locatios with both pH measurements and metal measurements:
    ph_and_metal_loc_set = ph_loc_set & metals_loc_set
    print(ph_and_metal_loc_set)


    # Catalog measurements that fulfill both ph and metal measurements:
    ph_and_metal = pd.concat([ow_ph,ow_metals])
    ph_and_metal =  ph_and_metal[ph_and_metal["Code"].isin(ph_and_metal_loc_set)]
    print("\n \n ph and metal measurements: ", ph_and_metal.head(20))


    per_location = pd.crosstab(ph_and_metal["Code"], ph_and_metal["Grootheid.Omschrijving"])
    
    per_loc_uniek_metaal= ph_and_metal[ph_and_metal["Grootheid.Code"]=="CONCTTE"]
    per_location['Unieke.Metalen']= per_loc_uniek_metaal.groupby("Code")["Parameter.Code"].nunique()
    per_location = per_location.sort_values(
    by=["Unieke.Metalen", "Zuurgraad"], ascending=False
)
    print(per_location.head(20))
    

    # ph_and_metal = ow[ow["Code"].isin(ph_and_metal_loc_set)]
    # print("\n \n location with both pH and metal", ph_and_metal , "\n \n")

    # print("Groupby loc")
    # # print(ph_and_metal.groupby("Code").agg(grootheid_n = ("Grootheid.Omschrijving", "size"), grootheid_uniq = ("Grootheid.Omschrijving", "nunique")))
    # print(ph_and_metal.groupby(["Code", "Parameter.Code"]).agg(grootheid_n = ("Grootheid.Omschrijving", "size"), grootheid_uniq = ("Grootheid.Omschrijving", "nunique")))

    
    # print(ph_and_metal.groupby("Code").head())


    # Groupby tests
    # print("Groupby location -> amount measurements  : \n",filtered_catalog.groupby("Code").agg(metingen=("Parameter.Code", "size"), compounds=("Parameter.Code", "nunique") ))

    # print("Groupby compound -> most common across locations  : \n",filtered_catalog.groupby("Parameter.Code")["Code"].nunique().sort_values(ascending=False))

    # print("Groupby grootheid -> unique grootheden?: \n", filtered_catalog.groupby(["Grootheid.Code", "Grootheid.Omschrijving"])["Code"].nunique().sort_values(ascending=False))

        # To DO: get amount of datasets with groupby and agg()
    # And then get the actual data and return df.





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
    get_ph_and_metals(selected_locations, selected_compounds)


    # print(catalog_selected_measurements.head(10))
    # params = get_data(catalog_selected_measurements)