import numpy as np
import pandas as pd
from pathlib import Path
from config import COMPOUND_LIST_FILE, COMPOUND_N


def distance_km(lat1, lon1, lat2, lon2):
    # haversine: afstand tussen twee punten op aarde
    r = 6371
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dlat, dlon = p2 - p1, np.radians(lon2) - np.radians(lon1)
    a = np.sin(dlat/2)**2 + np.cos(p1)*np.cos(p2)*np.sin(dlon/2)**2
    return 2 * r * np.arcsin(np.sqrt(a))



COMPOUND_LIST_PATH = Path(__file__).parent / COMPOUND_LIST_FILE

def get_compound_list(n=COMPOUND_N):
    compounds = pd.read_csv(COMPOUND_LIST_PATH).iloc[:, 0]
    compounds = compounds.dropna().astype(str).str.strip().drop_duplicates()
    return compounds.iloc[:n].tolist()