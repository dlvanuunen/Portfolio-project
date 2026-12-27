import psycopg
import os
from dotenv import load_dotenv

load_dotenv()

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
    UNIQUE (location, grootheid, parameter, hoedanigheid, ts)
);
"""

INSERT_SQL = """
INSERT INTO measurements
    (location, grootheid, parameter, parameter_omschrijving,
     parameter_wat_omschrijving, hoedanigheid, unit, ts,
     value_alfanumeriek, value)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT DO NOTHING
"""
def init_db():
    with get_conn() as conn:
        conn.execute(CREATE_SQL)

def insert_rows(rows):
      with get_conn() as con, con.cursor() as cur:
        cur.executemany(INSERT_SQL, rows)


def count_measurements():
    with get_conn() as con:
        return con.execute("SELECT COUNT(*) FROM measurements").fetchone()[0]



if __name__ == "__main__":

    init_db()
    print("Connected? rows:", count_measurements())