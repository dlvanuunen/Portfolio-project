# Water-Quality-Dashboard

A data project that collects **pH** and **metal** measurements from Dutch surface water using the **rws-waterinfo** Python package (Rijkswaterstaat data), stores them in **PostgreSQL** and shows them in a **Streamlit** dashboard. The goal was to build the full path from raw data to a dashboard.

Skills learned:
- Collecting measurement data with the **rws-waterinfo** package
- Cleaning and filtering data with **pandas**
- Writing **SQL** queries and preventing duplicate records
- Building interactive filters and charts with **Streamlit**
- Connecting to a cloud database and managing secrets

## ⚙️ How it works

- **Data ingestion** – Selects locations and compounds, fetches their measurements, cleans them and inserts them into the database.
- **Database** – Stores measurements in **PostgreSQL** on **Supabase**, including validation status and sample type (total or filtered).
- **Dashboard** – Select a **metal** and **location** to view pH alongside total and dissolved metal concentrations over time.