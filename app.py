from __future__ import annotations

from datetime import date, datetime

import altair as alt
import pandas as pd
import streamlit as st

from database import execute, init_database, next_id, read_table, run_query
from queries import ANALYSIS_QUERIES

st.set_page_config(
    page_title="Local Food Wastage Management System",
    page_icon="??",
    layout="wide",
)

ACCENT = "#16835b"

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.2rem; padding-bottom: 2rem;}
    h1, h2, h3 {letter-spacing: 0 !important;}
    div[data-testid="stMetric"] {background: #f7faf8; border: 1px solid #dce8e0; padding: 14px 16px; border-radius: 8px;}
    .small-note {color:#5f6f67; font-size:0.92rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

init_database()

STATUS_OPTIONS = ["Pending", "Completed", "Cancelled"]
FOOD_TYPES = ["Vegetarian", "Non-Vegetarian", "Vegan"]
MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snacks"]
PROVIDER_TYPES = ["Restaurant", "Supermarket", "Bakery", "Grocery Store", "Community Kitchen", "Canteen"]
RECEIVER_TYPES = ["NGO", "Shelter", "Community Center", "Food Bank", "Volunteer Group", "Individual"]


def safe_select(label: str, options: list, *, key: str, index: int = 0):
    return st.selectbox(label, options, index=index if options else None, key=key)


@st.cache_data(ttl=2)
def load_all_data():
    return {
        "providers": read_table("providers"),
        "receivers": read_table("receivers"),
        "food_listings": read_table("food_listings"),
        "claims": read_table("claims"),
    }


def refresh() -> None:
    st.cache_data.clear()
    st.rerun()


def dashboard(data: dict[str, pd.DataFrame]) -> None:
    providers = data["providers"]
    receivers = data["receivers"]
    food = data["food_listings"]
    claims = data["claims"]

    st.title("Local Food Wastage Management System")
    st.caption("A professional Streamlit + SQL dashboard for surplus food listing, claiming, CRUD operations, and food wastage analysis.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Providers", len(providers))
    c2.metric("Receivers", len(receivers))
    c3.metric("Food Listings", len(food))
    c4.metric("Available Quantity", int(food["Quantity"].sum()))

    st.subheader("Find Available Food")
    fc1, fc2, fc3, fc4 = st.columns(4)
    city = fc1.multiselect("City", sorted(food["Location"].dropna().unique()))
    provider_type = fc2.multiselect("Provider Type", sorted(food["Provider_Type"].dropna().unique()))
    food_type = fc3.multiselect("Food Type", sorted(food["Food_Type"].dropna().unique()))
    meal_type = fc4.multiselect("Meal Type", sorted(food["Meal_Type"].dropna().unique()))

    filtered = food.copy()
    if city:
        filtered = filtered[filtered["Location"].isin(city)]
    if provider_type:
        filtered = filtered[filtered["Provider_Type"].isin(provider_type)]
    if food_type:
        filtered = filtered[filtered["Food_Type"].isin(food_type)]
    if meal_type:
        filtered = filtered[filtered["Meal_Type"].isin(meal_type)]

    contact_df = filtered.merge(
        providers[["Provider_ID", "Name", "Address", "Contact"]],
        on="Provider_ID",
        how="left",
        suffixes=("", "_Provider"),
    )
    contact_df = contact_df.rename(columns={"Name": "Provider_Name"})
    st.dataframe(
        contact_df[["Food_ID", "Food_Name", "Quantity", "Expiry_Date", "Location", "Food_Type", "Meal_Type", "Provider_Name", "Address", "Contact"]],
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Distribution Insights")
    left, right = st.columns(2)
    city_qty = food.groupby("Location", as_index=False)["Quantity"].sum().sort_values("Quantity", ascending=False)
    left.altair_chart(
        alt.Chart(city_qty).mark_bar(color=ACCENT).encode(x=alt.X("Quantity:Q"), y=alt.Y("Location:N", sort="-x"), tooltip=["Location", "Quantity"]),
        use_container_width=True,
    )
    status_counts = claims["Status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Claims"]
    right.altair_chart(
        alt.Chart(status_counts).mark_arc(innerRadius=55).encode(theta="Claims:Q", color="Status:N", tooltip=["Status", "Claims"]),
        use_container_width=True,
    )


def sql_analysis() -> None:
    st.header("15 SQL Queries and Outputs")
    st.caption("Each section shows the business question, SQL query, and live output from the SQLite database.")
    for item in ANALYSIS_QUERIES:
        with st.expander(item["title"], expanded=item["title"].startswith("1.")):
            st.write(item["question"])
            st.code(item["sql"].strip(), language="sql")
            st.dataframe(run_query(item["sql"]), use_container_width=True, hide_index=True)


def add_provider_form() -> None:
    with st.form("add_provider"):
        st.write("Add Provider")
        name = st.text_input("Name")
        provider_type = st.selectbox("Type", PROVIDER_TYPES)
        address = st.text_input("Address")
        city = st.text_input("City")
        contact = st.text_input("Contact")
        if st.form_submit_button("Save Provider"):
            pid = next_id("providers", "Provider_ID")
            execute(
                "INSERT INTO providers VALUES (?, ?, ?, ?, ?, ?)",
                (pid, name.strip(), provider_type, address.strip(), city.strip(), contact.strip()),
            )
            st.success("Provider added.")
            refresh()


def add_receiver_form() -> None:
    with st.form("add_receiver"):
        st.write("Add Receiver")
        name = st.text_input("Name")
        receiver_type = st.selectbox("Type", RECEIVER_TYPES)
        city = st.text_input("City")
        contact = st.text_input("Contact")
        if st.form_submit_button("Save Receiver"):
            rid = next_id("receivers", "Receiver_ID")
            execute("INSERT INTO receivers VALUES (?, ?, ?, ?, ?)", (rid, name.strip(), receiver_type, city.strip(), contact.strip()))
            st.success("Receiver added.")
            refresh()


def add_food_form(data: dict[str, pd.DataFrame]) -> None:
    providers = data["providers"]
    with st.form("add_food"):
        st.write("Add Food Listing")
        food_name = st.text_input("Food Name")
        quantity = st.number_input("Quantity", min_value=0, step=1)
        expiry = st.date_input("Expiry Date", min_value=date.today())
        provider_label = st.selectbox(
            "Provider",
            [f"{row.Provider_ID} - {row.Name}" for row in providers.itertuples()],
        )
        provider_id = int(provider_label.split(" - ")[0]) if provider_label else None
        provider_type = providers.loc[providers["Provider_ID"] == provider_id, "Type"].iloc[0] if provider_id else "Restaurant"
        location = st.text_input("Location / City")
        food_type = st.selectbox("Food Type", FOOD_TYPES)
        meal_type = st.selectbox("Meal Type", MEAL_TYPES)
        if st.form_submit_button("Save Food Listing"):
            fid = next_id("food_listings", "Food_ID")
            execute(
                "INSERT INTO food_listings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (fid, food_name.strip(), int(quantity), expiry.isoformat(), provider_id, provider_type, location.strip(), food_type, meal_type),
            )
            st.success("Food listing added.")
            refresh()


def add_claim_form(data: dict[str, pd.DataFrame]) -> None:
    food = data["food_listings"]
    receivers = data["receivers"]
    with st.form("add_claim"):
        st.write("Add Claim")
        food_label = st.selectbox("Food Item", [f"{row.Food_ID} - {row.Food_Name}" for row in food.itertuples()])
        receiver_label = st.selectbox("Receiver", [f"{row.Receiver_ID} - {row.Name}" for row in receivers.itertuples()])
        status = st.selectbox("Status", STATUS_OPTIONS)
        if st.form_submit_button("Save Claim"):
            cid = next_id("claims", "Claim_ID")
            food_id = int(food_label.split(" - ")[0])
            receiver_id = int(receiver_label.split(" - ")[0])
            execute(
                "INSERT INTO claims VALUES (?, ?, ?, ?, ?)",
                (cid, food_id, receiver_id, status, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
            st.success("Claim added.")
            refresh()


def update_delete_section(table: str, data: pd.DataFrame, id_column: str) -> None:
    st.write(f"Update or delete records in `{table}`")
    if data.empty:
        st.info("No records available.")
        return
    record_id = st.selectbox("Choose ID", data[id_column].tolist(), key=f"{table}_select")
    row = data[data[id_column] == record_id].iloc[0].to_dict()

    with st.form(f"edit_{table}"):
        values = {}
        for column, value in row.items():
            if column == id_column:
                st.text_input(column, value=value, disabled=True)
                values[column] = value
            elif column in {"Quantity"}:
                values[column] = st.number_input(column, min_value=0, value=int(value), step=1)
            elif column == "Status":
                values[column] = st.selectbox(column, STATUS_OPTIONS, index=STATUS_OPTIONS.index(value) if value in STATUS_OPTIONS else 0)
            else:
                values[column] = st.text_input(column, value=str(value))
        save, delete = st.columns(2)
        if save.form_submit_button("Update Record"):
            set_clause = ", ".join([f"{col} = ?" for col in data.columns if col != id_column])
            params = tuple(values[col] for col in data.columns if col != id_column) + (record_id,)
            execute(f"UPDATE {table} SET {set_clause} WHERE {id_column} = ?", params)
            st.success("Record updated.")
            refresh()
        if delete.form_submit_button("Delete Record"):
            execute(f"DELETE FROM {table} WHERE {id_column} = ?", (record_id,))
            st.warning("Record deleted.")
            refresh()


def crud_page(data: dict[str, pd.DataFrame]) -> None:
    st.header("CRUD Operations")
    st.caption("Add, update, and remove providers, receivers, food listings, and claims.")

    add_tab, edit_tab, data_tab = st.tabs(["Add Records", "Update / Delete", "Current Tables"])
    with add_tab:
        c1, c2 = st.columns(2)
        with c1:
            add_provider_form()
            add_food_form(data)
        with c2:
            add_receiver_form()
            add_claim_form(data)

    with edit_tab:
        table = st.selectbox("Table", ["providers", "receivers", "food_listings", "claims"])
        id_column = {
            "providers": "Provider_ID",
            "receivers": "Receiver_ID",
            "food_listings": "Food_ID",
            "claims": "Claim_ID",
        }[table]
        update_delete_section(table, data[table], id_column)

    with data_tab:
        for table_name, df in data.items():
            st.subheader(table_name.replace("_", " ").title())
            st.dataframe(df, use_container_width=True, hide_index=True)


def about_page() -> None:
    st.header("Project Summary")
    st.write(
        "This project connects surplus food providers with receivers such as NGOs, shelters, community groups, and individuals. "
        "It stores all records in SQL, supports CRUD operations, provides filters for available food, and generates live analysis outputs."
    )
    st.markdown(
        """
        **Core features**
        - SQLite database with providers, receivers, food listings, and claims tables.
        - Streamlit dashboard with location, provider, food type, and meal type filters.
        - Provider contact information for direct coordination.
        - Full CRUD for all project tables.
        - 15 SQL analysis queries with live outputs and visual insights.
        """
    )


def main() -> None:
    data = load_all_data()
    page = st.sidebar.radio("Navigation", ["Dashboard", "SQL Analysis", "CRUD Operations", "About Project"])
    if st.sidebar.button("Reload seed CSV data"):
        init_database(force=True)
        refresh()
    st.sidebar.markdown('<p class="small-note">Built with Python, SQLite, pandas, Altair, and Streamlit.</p>', unsafe_allow_html=True)

    if page == "Dashboard":
        dashboard(data)
    elif page == "SQL Analysis":
        sql_analysis()
    elif page == "CRUD Operations":
        crud_page(data)
    else:
        about_page()


if __name__ == "__main__":
    main()
