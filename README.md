# Water-Quality-Dashboard

A data project that collects **pH** and **metal** measurements from Dutch surface water using the **rws-waterinfo** Python package (Rijkswaterstaat data), stores them in **PostgreSQL** and shows them in a **Streamlit** dashboard. The goal was to build the full path from raw data to a dashboard.

Skills learned:
- Collecting measurement data with the **rws-waterinfo** package
- Cleaning and filtering data with **pandas**
- Running a local **PostgreSQL** database with **Docker** for testing
- Writing **SQL** queries and preventing duplicate records
- Building interactive filters and charts with **Streamlit**
- Connecting to a cloud database and managing secrets


## ⚙️ How it works

- **Data ingestion** – `fetch.py` selects locations within a set distance (in km) of the coordinates in `config.py` and reads the metals of interest from `metals.csv`. It filters the `rws-waterinfo` catalogue to locations listing both pH and at least one of those metals, then fetches, cleans and stores their measurements.
- **Database** – Stores measurements in **PostgreSQL** on **Supabase**, including sample type (total or filtered), with a unique constraint to prevent duplicates.
- **Dashboard** – Select a **metal** and **location** to view pH alongside total and dissolved concentrations over time. Repeat values are averaged.