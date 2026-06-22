import datetime as dt

import pandas as pd
import pyodbc
import streamlit as st

# ==========================================================================
# PAGE CONFIG
# ==========================================================================
st.set_page_config(
    page_title="Local Food Wastage Management System",
    page_icon="🥗",
    layout="wide",
)

# ==========================================================================
# DATABASE CONNECTION
# ==========================================================================


@st.cache_resource(show_spinner="Connecting to SQL Server...")
def get_connection(server, database, auth_mode, username, password, driver):
    if auth_mode == "Windows Authentication":
        conn_str = (
            f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};"
            f"Trusted_Connection=yes;"
        )
    else:
        conn_str = (
            f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};"
            f"UID={username};PWD={password};"
        )
    return pyodbc.connect(conn_str, autocommit=False)


def run_query(conn, sql, params=None):
    """Read-only SELECT -> DataFrame."""
    return pd.read_sql(sql, conn, params=params)


def run_action(conn, sql, params=None):
    """INSERT / UPDATE / DELETE. Commits on success, rolls back on error."""
    cur = conn.cursor()
    try:
        cur.execute(sql, params or [])
        conn.commit()
        return True, None
    except Exception as exc:  # noqa: BLE001
        conn.rollback()
        return False, str(exc)
    finally:
        cur.close()


# ---- Sidebar: connection settings ---------------------------------------
# ---- Sidebar: connection settings ---------------------------------------
st.sidebar.title("🥗 Food Wastage MS")

with st.sidebar.expander("Database connection", expanded=True):
    server = st.text_input(
        "Server",
        value=r".\SQLEXPRESS"
    )

    database = st.text_input(
        "Database",
        value="FoodWastageDB"
    )

    driver = st.text_input(
        "ODBC Driver",
        value="ODBC Driver 17 for SQL Server"
    )

    auth_mode = st.radio(
        "Authentication",
        ["Windows Authentication", "SQL Server Authentication"]
    )

    username = ""
    password = ""

    if auth_mode == "SQL Server Authentication":
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

    connect_clicked = st.button(
        "Connect / Reconnect",
        use_container_width=True
    )

if connect_clicked:
    get_connection.clear()

try:
    conn = get_connection(server, database, auth_mode, username, password, driver)
    db_ok = True
except Exception as exc:  # noqa: BLE001
    db_ok = False
    st.sidebar.error(f"Connection failed: {exc}")

page = st.sidebar.radio(
    "Navigate",
    ["Home", "Browse & Filter Listings", "Contact Directory", "Manage Listings (CRUD)", "SQL Insights (17 Queries)"],
)

if not db_ok:
    st.error(
        "Not connected to SQL Server. Fill in the connection details in the sidebar and click "
        "**Connect / Reconnect**. Make sure you have already run `sql/food_wastage_management.sql` "
        "to create and populate the database."
    )
    st.stop()

# ==========================================================================
# THE 17 ANALYSIS QUERIES  (mirrors sql/food_wastage_management.sql, Section 7)
# ==========================================================================
QUERIES = {
    "Q1. Providers & receivers per city": """
        SELECT COALESCE(p.City, r.City) AS City,
               COALESCE(p.Provider_Count, 0) AS Provider_Count,
               COALESCE(r.Receiver_Count, 0) AS Receiver_Count
        FROM (SELECT City, COUNT(*) AS Provider_Count FROM Providers GROUP BY City) p
        FULL OUTER JOIN (SELECT City, COUNT(*) AS Receiver_Count FROM Receivers GROUP BY City) r
            ON p.City = r.City
        ORDER BY City;
    """,
    "Q2. Provider type contributing most food (by quantity)": """
        SELECT TOP 5 Provider_Type, SUM(Quantity) AS Total_Quantity_Contributed
        FROM Food_Listings GROUP BY Provider_Type ORDER BY Total_Quantity_Contributed DESC;
    """,
    "Q3. Provider contacts in a city": """
        SELECT Name, Type, Address, Contact FROM Providers WHERE City = ?;
    """,
    "Q4. Receivers who claimed the most food": """
        SELECT TOP 10 r.Receiver_ID, r.Name, r.Type, SUM(f.Quantity) AS Total_Quantity_Claimed
        FROM Claims c
        JOIN Receivers r ON c.Receiver_ID = r.Receiver_ID
        JOIN Food_Listings f ON c.Food_ID = f.Food_ID
        WHERE c.Status = 'Completed'
        GROUP BY r.Receiver_ID, r.Name, r.Type
        ORDER BY Total_Quantity_Claimed DESC;
    """,
    "Q5. Total quantity of food available": """
        SELECT SUM(Quantity) AS Total_Food_Available FROM Food_Listings;
    """,
    "Q6. City with the highest number of listings": """
        SELECT TOP 10 Location AS City, COUNT(*) AS Listing_Count, SUM(Quantity) AS Total_Quantity
        FROM Food_Listings GROUP BY Location ORDER BY Listing_Count DESC;
    """,
    "Q7. Most commonly available food types": """
        SELECT Food_Type, COUNT(*) AS Listing_Count, SUM(Quantity) AS Total_Quantity
        FROM Food_Listings GROUP BY Food_Type ORDER BY Listing_Count DESC;
    """,
    "Q8. Claim count per food item": """
        SELECT f.Food_ID, f.Food_Name, COUNT(c.Claim_ID) AS Claim_Count
        FROM Food_Listings f LEFT JOIN Claims c ON f.Food_ID = c.Food_ID
        GROUP BY f.Food_ID, f.Food_Name ORDER BY Claim_Count DESC;
    """,
    "Q9. Provider with most successful (completed) claims": """
        SELECT TOP 10 p.Provider_ID, p.Name, COUNT(c.Claim_ID) AS Successful_Claims
        FROM Claims c
        JOIN Food_Listings f ON c.Food_ID = f.Food_ID
        JOIN Providers p ON f.Provider_ID = p.Provider_ID
        WHERE c.Status = 'Completed'
        GROUP BY p.Provider_ID, p.Name ORDER BY Successful_Claims DESC;
    """,
    "Q10. Claim status percentage breakdown": """
        SELECT Status, COUNT(*) AS Claim_Count,
               CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5,2)) AS Percentage
        FROM Claims GROUP BY Status ORDER BY Claim_Count DESC;
    """,
    "Q11. Average quantity claimed per receiver": """
        SELECT AVG(Receiver_Total) AS Avg_Quantity_Claimed_Per_Receiver FROM (
            SELECT c.Receiver_ID, SUM(f.Quantity) AS Receiver_Total
            FROM Claims c JOIN Food_Listings f ON c.Food_ID = f.Food_ID
            WHERE c.Status = 'Completed' GROUP BY c.Receiver_ID
        ) AS PerReceiver;
    """,
    "Q12. Meal type claimed the most": """
        SELECT f.Meal_Type, COUNT(c.Claim_ID) AS Claim_Count
        FROM Claims c JOIN Food_Listings f ON c.Food_ID = f.Food_ID
        GROUP BY f.Meal_Type ORDER BY Claim_Count DESC;
    """,
    "Q13. Total quantity donated by each provider": """
        SELECT TOP 20 p.Provider_ID, p.Name, p.Type, SUM(f.Quantity) AS Total_Quantity_Donated
        FROM Providers p JOIN Food_Listings f ON p.Provider_ID = f.Provider_ID
        GROUP BY p.Provider_ID, p.Name, p.Type ORDER BY Total_Quantity_Donated DESC;
    """,
    "Q14. Soon-to-expire, never-claimed listings (wastage risk)": """
        DECLARE @AsOfDate DATE = (SELECT MAX(Expiry_Date) FROM Food_Listings);
        SELECT f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date,
               DATEDIFF(DAY, @AsOfDate, f.Expiry_Date) AS Days_To_AsOfDate,
               f.Location, p.Name AS Provider_Name, p.Contact AS Provider_Contact
        FROM Food_Listings f JOIN Providers p ON f.Provider_ID = p.Provider_ID
        WHERE f.Expiry_Date BETWEEN DATEADD(DAY, -7, @AsOfDate) AND @AsOfDate
          AND NOT EXISTS (SELECT 1 FROM Claims c WHERE c.Food_ID = f.Food_ID AND c.Status = 'Completed')
        ORDER BY f.Expiry_Date ASC;
    """,
    "Q15. Monthly claim trend": """
        SELECT FORMAT([Timestamp], 'yyyy-MM') AS Claim_Month, COUNT(*) AS Total_Claims,
               SUM(CASE WHEN Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims
        FROM Claims GROUP BY FORMAT([Timestamp], 'yyyy-MM') ORDER BY Claim_Month;
    """,
    "Q16. Providers whose listings have never been claimed": """
        SELECT TOP 20 p.Provider_ID, p.Name, p.City,
               COUNT(f.Food_ID) AS Unclaimed_Listings, SUM(f.Quantity) AS Unclaimed_Quantity
        FROM Providers p
        JOIN Food_Listings f ON p.Provider_ID = f.Provider_ID
        LEFT JOIN Claims c ON f.Food_ID = c.Food_ID
        WHERE c.Claim_ID IS NULL
        GROUP BY p.Provider_ID, p.Name, p.City ORDER BY Unclaimed_Quantity DESC;
    """,
    "Q17. Claim activity by receiver type": """
        SELECT r.Type AS Receiver_Type, COUNT(c.Claim_ID) AS Total_Claims,
               SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims
        FROM Claims c JOIN Receivers r ON c.Receiver_ID = r.Receiver_ID
        GROUP BY r.Type ORDER BY Total_Claims DESC;
    """,
}

# ==========================================================================
# PAGE: HOME
# ==========================================================================
if page == "Home":
    st.title("🥗 Local Food Wastage Management System")
    st.caption("Connecting surplus food providers to people and organizations in need.")

    kpis = run_query(conn, """
        SELECT
            (SELECT COUNT(*) FROM Providers) AS Providers,
            (SELECT COUNT(*) FROM Receivers) AS Receivers,
            (SELECT COUNT(*) FROM Food_Listings) AS Listings,
            (SELECT SUM(Quantity) FROM Food_Listings) AS Total_Quantity,
            (SELECT COUNT(*) FROM Claims) AS Claims,
            (SELECT CAST(100.0 * SUM(CASE WHEN Status='Completed' THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1))
             FROM Claims) AS Completion_Rate
    """).iloc[0]

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Providers", int(kpis["Providers"]))
    c2.metric("Receivers", int(kpis["Receivers"]))
    c3.metric("Food Listings", int(kpis["Listings"]))
    c4.metric("Total Quantity", f"{int(kpis['Total_Quantity']):,}")
    c5.metric("Total Claims", int(kpis["Claims"]))
    c6.metric("Completion Rate", f"{kpis['Completion_Rate']}%")

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Food type mix")
        df = run_query(conn, "SELECT Food_Type, COUNT(*) AS Listings FROM Food_Listings GROUP BY Food_Type")
        st.bar_chart(df.set_index("Food_Type"))
    with col2:
        st.subheader("Claim status breakdown")
        df = run_query(conn, "SELECT Status, COUNT(*) AS Claims FROM Claims GROUP BY Status")
        st.bar_chart(df.set_index("Status"))

# ==========================================================================
# PAGE: BROWSE & FILTER LISTINGS
# ==========================================================================
elif page == "Browse & Filter Listings":
    st.title("Browse & Filter Food Listings")

    meta = run_query(conn, "SELECT DISTINCT Location FROM Food_Listings ORDER BY Location")
    food_types = run_query(conn, "SELECT DISTINCT Food_Type FROM Food_Listings ORDER BY Food_Type")
    meal_types = run_query(conn, "SELECT DISTINCT Meal_Type FROM Food_Listings ORDER BY Meal_Type")
    providers_list = run_query(conn, "SELECT DISTINCT Name FROM Providers ORDER BY Name")

    f1, f2, f3, f4 = st.columns(4)
    city_f = f1.selectbox("City", ["All"] + meta["Location"].tolist())
    type_f = f2.selectbox("Food Type", ["All"] + food_types["Food_Type"].tolist())
    meal_f = f3.selectbox("Meal Type", ["All"] + meal_types["Meal_Type"].tolist())
    provider_f = f4.selectbox("Provider", ["All"] + providers_list["Name"].tolist())

    sql = """
        SELECT f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date, f.Food_Type, f.Meal_Type,
               f.Location, p.Name AS Provider_Name, p.Type AS Provider_Type, p.Contact AS Provider_Contact
        FROM Food_Listings f JOIN Providers p ON f.Provider_ID = p.Provider_ID
        WHERE (? = 'All' OR f.Location = ?)
          AND (? = 'All' OR f.Food_Type = ?)
          AND (? = 'All' OR f.Meal_Type = ?)
          AND (? = 'All' OR p.Name = ?)
        ORDER BY f.Expiry_Date ASC
    """
    params = [city_f, city_f, type_f, type_f, meal_f, meal_f, provider_f, provider_f]
    results = run_query(conn, sql, params)

    st.caption(f"{len(results)} listing(s) match your filters")
    st.dataframe(results, use_container_width=True, hide_index=True)

    if not results.empty:
        st.subheader("Quantity available by city (filtered results)")
        st.bar_chart(results.groupby("Location")["Quantity"].sum())

# ==========================================================================
# PAGE: CONTACT DIRECTORY
# ==========================================================================
elif page == "Contact Directory":
    st.title("Provider & Receiver Contact Directory")
    st.caption("Use this to coordinate pickup / delivery directly.")

    tab1, tab2 = st.tabs(["Providers", "Receivers"])

    with tab1:
        cities = run_query(conn, "SELECT DISTINCT City FROM Providers ORDER BY City")
        city_choice = st.selectbox("Filter providers by city", ["All"] + cities["City"].tolist(), key="prov_city")
        sql = "SELECT Name, Type, Address, City, Contact FROM Providers WHERE (? = 'All' OR City = ?) ORDER BY Name"
        df = run_query(conn, sql, [city_choice, city_choice])
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tab2:
        cities = run_query(conn, "SELECT DISTINCT City FROM Receivers ORDER BY City")
        city_choice2 = st.selectbox("Filter receivers by city", ["All"] + cities["City"].tolist(), key="recv_city")
        sql = "SELECT Name, Type, City, Contact FROM Receivers WHERE (? = 'All' OR City = ?) ORDER BY Name"
        df = run_query(conn, sql, [city_choice2, city_choice2])
        st.dataframe(df, use_container_width=True, hide_index=True)

# ==========================================================================
# PAGE: CRUD MANAGEMENT
# ==========================================================================
elif page == "Manage Listings (CRUD)":
    st.title("Manage Food Listings & Claims")

    tab_add, tab_update, tab_delete, tab_claim = st.tabs(
        ["➕ Add Listing", "✏️ Update Listing", "🗑️ Delete Listing", "📦 Update Claim Status"]
    )

    # ---- CREATE ----------------------------------------------------------
    with tab_add:
        st.subheader("Add a new food listing")
        with st.form("add_form"):
            food_id = st.number_input("Food_ID (must be unique)", min_value=1, step=1)
            food_name = st.text_input("Food Name")
            quantity = st.number_input("Quantity", min_value=1, step=1)
            expiry = st.date_input("Expiry Date", value=dt.date.today())
            provider_id = st.number_input("Provider_ID (must already exist)", min_value=1, step=1)
            provider_type = st.selectbox("Provider Type", ["Restaurant", "Grocery Store", "Supermarket", "Catering Service"])
            location = st.text_input("Location (city)")
            food_type = st.selectbox("Food Type", ["Vegetarian", "Non-Vegetarian", "Vegan"])
            meal_type = st.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner", "Snacks"])
            submitted = st.form_submit_button("Add Listing")
        if submitted:
            sql = """INSERT INTO Food_Listings
                      (Food_ID, Food_Name, Quantity, Expiry_Date, Provider_ID, Provider_Type, Location, Food_Type, Meal_Type)
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"""
            ok, err = run_action(conn, sql, [food_id, food_name, quantity, expiry, provider_id,
                                              provider_type, location, food_type, meal_type])
            if ok:
                st.success(f"Listing {food_id} added.")
            else:
                st.error(f"Could not add listing: {err}")

    # ---- UPDATE ------------------------------------------------------------
    with tab_update:
        st.subheader("Update an existing listing's quantity / expiry")
        food_id_u = st.number_input("Food_ID to update", min_value=1, step=1, key="upd_id")
        new_qty = st.number_input("New Quantity", min_value=0, step=1, key="upd_qty")
        new_expiry = st.date_input("New Expiry Date", value=dt.date.today(), key="upd_exp")
        if st.button("Update Listing"):
            sql = "UPDATE Food_Listings SET Quantity = ?, Expiry_Date = ? WHERE Food_ID = ?"
            ok, err = run_action(conn, sql, [new_qty, new_expiry, food_id_u])
            if ok:
                st.success(f"Listing {food_id_u} updated.")
            else:
                st.error(f"Could not update listing: {err}")

    # ---- DELETE ------------------------------------------------------------
    with tab_delete:
        st.subheader("Delete a listing")
        st.caption("Only allowed if the listing has no associated claims, to protect data integrity.")
        food_id_d = st.number_input("Food_ID to delete", min_value=1, step=1, key="del_id")
        if st.button("Delete Listing", type="primary"):
            sql = """DELETE FROM Food_Listings
                      WHERE Food_ID = ? AND NOT EXISTS (SELECT 1 FROM Claims WHERE Food_ID = ?)"""
            ok, err = run_action(conn, sql, [food_id_d, food_id_d])
            if ok:
                st.success(f"Listing {food_id_d} deleted (if it existed and had no claims).")
            else:
                st.error(f"Could not delete listing: {err}")

    # ---- CLAIM STATUS --------------------------------------------------------
    with tab_claim:
        st.subheader("Update a claim's status")
        claim_id_c = st.number_input("Claim_ID", min_value=1, step=1, key="claim_id")
        new_status = st.selectbox("New Status", ["Pending", "Completed", "Cancelled"])
        if st.button("Update Claim Status"):
            sql = "UPDATE Claims SET Status = ? WHERE Claim_ID = ?"
            ok, err = run_action(conn, sql, [new_status, claim_id_c])
            if ok:
                st.success(f"Claim {claim_id_c} set to {new_status}.")
            else:
                st.error(f"Could not update claim: {err}")

# ==========================================================================
# PAGE: SQL INSIGHTS
# ==========================================================================
elif page == "SQL Insights (17 Queries)":
    st.title("SQL Insights")
    st.caption("Run any of the 17 analysis queries directly against the live database.")

    choice = st.selectbox("Choose a query", list(QUERIES.keys()))
    sql = QUERIES[choice]

    params = None
    if choice.startswith("Q3."):
        cities = run_query(conn, "SELECT DISTINCT City FROM Providers ORDER BY City")
        city_pick = st.selectbox("City", cities["City"].tolist())
        params = [city_pick]

    if st.button("Run Query", type="primary"):
        df = run_query(conn, sql, params)
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Auto-chart for 2-column numeric results
        if df.shape[1] == 2 and pd.api.types.is_numeric_dtype(df.iloc[:, 1]):
            st.bar_chart(df.set_index(df.columns[0]))

        st.download_button(
            "Download results as CSV",
            df.to_csv(index=False).encode("utf-8"),
            file_name=f"{choice.split('.')[0]}_results.csv",
            mime="text/csv",
        )
