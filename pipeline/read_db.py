# Small python file for testing DB connection and queries
import pandas as pd
import pipeline.db as db


def query(sql, params=None):



    with db.get_conn() as con, con.cursor() as cur:
        cur.execute(sql, params)
        # cols = [c.name for c in cur.description]
        # return pd.DataFrame(cur.fetchall(), columns=cols)





# =============================================================================
#  MOVED TO
#  db.py
# =============================================================================



# # Get available compounds.

# def read_available_compounds():

#     sql = """SELECT DISTINCT parameter
#              FROM measurements
#              WHERE TRIM(parameter) <> ''
#              ORDER BY parameter"""

#     with db.get_conn() as con, con.cursor() as cur:
#         cur.execute(sql)
#         return [row[0] for row in cur.fetchall()]


# def read_available_locations():

#     sql = """SELECT DISTINCT location
#             FROM measurements
#             WHERE TRIM(location) <> ''
#             ORDER BY location"""

#     with db.get_conn() as con, con.cursor() as cur:
#         cur.execute(sql)
#         return [row[0] for row in cur.fetchall()]



# def read_selected_compound(compound):

#     sql = """SELECT *
#                 FROM measurements
#                 WHERE parameter = %s
#                 ORDER BY ts ASC"""
#     params = compound, 
    
#     with db.get_conn() as con, con.cursor() as cur:
#         cur.execute(sql, params)
    
#         cols = [c.name for c in cur.description]
#         return pd.DataFrame(cur.fetchall(), columns=cols)



# def read_selected_location(location):

#     sql = """SELECT *
#                 FROM measurements
#                 WHERE location = %s
#                 ORDER BY ts ASC"""
#     params = location, 
    
#     with db.get_conn() as con, con.cursor() as cur:
#         cur.execute(sql, params)
    
#         cols = [c.name for c in cur.description]
#         return pd.DataFrame(cur.fetchall(), columns=cols)




if __name__ == "__main__":


    # TESTING SUPABASE
    # db.count_measurements()
    # db.init_db()
    db.count_measurements()


    # df = db.read_selected_data("Cu")
    # keys = ["location", "grootheid", "parameter", "hoedanigheid", "unit", "ts"]
    # print(df.duplicated(keys).sum())    # should be 0
    # print(df["hoedanigheid"].unique())


    # sql="""ALTER TABLE measurements
    # ADD COLUMN type text GENERATED ALWAYS AS
    #     (COALESCE(NULLIF(parameter, ''), grootheid)) STORED;"""


    # sql="""ALTER TABLE measurements DROP COLUMN compound;"""


    # sql="""DROP TABLE measurements"""

    # query(sql)


    # df = db.read_selected_data("Cu")
    # print("DF only filter copper:")
    # print(df.head(20))

   
    # df=db.read_selected_data("Cu", "brienenoord" )
    # print("DF filter copper and location:")
    # print(df.head(20))




    # compounds = read_available_compounds()
    # print(f"There are: {len(compounds)} available compounds, namely: {', '.join(compounds)}")


    # locations = read_available_locations()
    # print(f"There are: {len(locations)} available locations, namely: {', '.join(locations)}")

    # data = read_selected_compound("Cu")
    # print(data.head(30))


# Test
    # with db.get_conn() as con, con.cursor() as cur:
    #     cur.execute("SELECT grootheid, COUNT(*) FROM measurements GROUP BY grootheid")
    #     print(cur.fetchall())
    # data = db.read_selected_compound("test")
    # print(data)
    # data.to_csv("./pipeline/data/read_selected_compound_results.csv", sep="\t")




    # print(query("SELECT * FROM measurements WHERE parameter = 'Cu'   ORDER BY ts DESC LIMIT 10"))