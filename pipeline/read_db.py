# Small read script for testing connection and querying the database
import pandas as pd
from db import get_conn


def query(sql, params=None):

    with get_conn() as con, con.cursor() as cur:
        cur.execute(sql, params)
        cols = [c.name for c in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=cols)


if __name__ == "__main__":


    print(query("SELECT * FROM measurements WHERE parameter = 'Cu'   ORDER BY ts DESC LIMIT 10"))