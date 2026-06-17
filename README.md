# Local Food Wastage Management System

A ready-to-use Streamlit + SQL project for managing surplus food donations, receivers, claims, CRUD operations, filtering, and analysis.

## Project Features

- Providers, receivers, food listings, and claims stored in SQLite.
- Streamlit dashboard with filters by city, provider type, food type, and meal type.
- Provider contact details displayed for direct coordination.
- Full CRUD operations for all four tables.
- 15 SQL queries with live outputs.
- Charts for city-wise food quantity and claim status distribution.
- Seed CSV data included in `data/` so the project runs immediately.

## Files

- `app.py` - Streamlit application.
- `database.py` - SQLite schema, data loading, and helper functions.
- `queries.py` - 15 SQL analysis queries.
- `init_db.py` - Rebuilds the SQLite database from CSV files.
- `data/providers_data.csv` - Provider records.
- `data/receivers_data.csv` - Receiver records.
- `data/food_listings_data.csv` - Food availability records.
- `data/claims_data.csv` - Claim records.
- `requirements.txt` - Required Python packages.

## How To Run

Open a terminal in this folder and run:

```bash
pip install -r requirements.txt
python init_db.py
streamlit run app.py
```

The app will open in your browser. If it does not open automatically, copy the local URL shown in the terminal.

## Replace With Official Dataset

If you receive official CSV files, replace these files inside the `data/` folder with the same filenames:

- `providers_data.csv`
- `receivers_data.csv`
- `food_listings_data.csv`
- `claims_data.csv`

Then run:

```bash
python init_db.py
```

## SQL Questions Covered

1. Providers and receivers by city.
2. Provider type contributing the most food.
3. Provider contact information by city.
4. Receivers with the most claims.
5. Total quantity of food available.
6. City with the highest number of listings.
7. Most commonly available food types.
8. Claims made for each food item.
9. Provider with highest successful claims.
10. Completed vs pending vs cancelled claim percentage.
11. Average quantity claimed per receiver.
12. Meal type claimed the most.
13. Total quantity donated by each provider.
14. Food expiring in the next three days.
15. Highest demand locations by completed claims.

## Submission Notes

This project satisfies the brief requirements: SQL database creation, data preparation, analysis queries, filtering, CRUD operations, provider contact visibility, Streamlit interface, and EDA-style visual insights.
