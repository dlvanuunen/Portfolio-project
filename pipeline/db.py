import psycopg
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()


# =============================================================================
#  Init Connection
#  And create table if not exists
# =============================================================================

def get_conn():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


CREATE_SQL = """
CREATE TABLE IF NOT EXISTS measurements (
    location                    text        NOT NULL,
    grootheid                   text        NOT NULL,
    parameter                   text        NOT NULL DEFAULT '',
    parameter_omschrijving      text,
    parameter_wat_omschrijving  text,
    hoedanigheid                text        NOT NULL DEFAULT '',
    unit                        text,
    ts                          timestamptz NOT NULL,
    value_alfanumeriek          text,
    value                       double precision,
    type                    text GENERATED ALWAYS AS
    (COALESCE(NULLIF(parameter, ''), grootheid)) STORED,
    status                      text        DEFAULT 'Ongecontroleerd',

    UNIQUE NULLS NOT DISTINCT
    (location, grootheid, parameter, hoedanigheid, ts, status,
     value, value_alfanumeriek)
);
"""


def init_db():
    with get_conn() as conn:
        conn.execute(CREATE_SQL)


# =============================================================================
#  DATA INSERTION
#  Insert rows, only insert unique 
# =============================================================================


INSERT_SQL = """
INSERT INTO measurements
    (location, grootheid, parameter, parameter_omschrijving,
     parameter_wat_omschrijving, hoedanigheid, unit, ts,
     value_alfanumeriek, value, status)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT DO NOTHING
"""


def insert_rows(rows):
    with get_conn() as con, con.cursor() as cur:
        cur.executemany(INSERT_SQL, rows)


# =============================================================================
#  DATA ACCESS
#  Read functions for the Streamlit dashboard and its plots
# =============================================================================

def count_measurements():
    with get_conn() as con:
        return con.execute("SELECT COUNT(*) FROM measurements").fetchone()[0]


# Get available compounds as list.
def read_available_compounds():

    sql = """SELECT DISTINCT parameter
             FROM measurements
             WHERE TRIM(parameter) <> ''
             ORDER BY parameter"""

    with get_conn() as con, con.cursor() as cur:
        cur.execute(sql)
        return [row[0] for row in cur.fetchall()]

# Get available locations as list


def read_available_locations():

    sql = """SELECT DISTINCT location
            FROM measurements
            WHERE TRIM(location) <> ''
            ORDER BY location"""

    with get_conn() as con, con.cursor() as cur:
        cur.execute(sql)
        return [row[0] for row in cur.fetchall()]


# Get dataframe with only measurements of selected compound
def read_selected_compound(compound):

    sql = """SELECT *
                FROM measurements
                WHERE (parameter = %s OR grootheid = 'pH')
                ORDER BY ts ASC"""
    params = compound,

    with get_conn() as con, con.cursor() as cur:
        cur.execute(sql, params)

        cols = [c.name for c in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=cols)

def read_selected_data(compound, location=None):
    
    # Build
    sql = """SELECT location, grootheid, parameter, hoedanigheid, unit, ts,
                    AVG(value)::float AS value
             FROM measurements
             WHERE (parameter = %s OR grootheid = 'pH')
               AND status = 'Gecontroleerd'
               AND value < %s
          """
    params = [compound, 999_999]

    if location is not None:
        sql += " AND location = %s"
        params.append(location)

    sql += """ GROUP BY location, grootheid, parameter, hoedanigheid, unit, ts
               ORDER BY ts"""


    with get_conn() as con, con.cursor() as cur:
        cur.execute(sql, params)

        cols = [c.name for c in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=cols)




    






if __name__ == "__main__":

    init_db()
    print("Connected? rows:", count_measurements())

    df = read_selected_compound("Cu")
    print(len(df))
    print(df.head())
