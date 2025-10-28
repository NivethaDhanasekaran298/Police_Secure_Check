import streamlit as st
import pandas as pd
import pymysql

#  Create a database connection
def create_connection():
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='1234',
            database='securecheck',
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except Exception as e:
        st.error(f"Database Connection Error: {e}")
        return None


#  Fetch data from database
def fetch_data(query):
    connection = create_connection()
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(query)
                result = cursor.fetchall()
                df = pd.DataFrame(result)
                return df
        except Exception as e:
            st.error(f"Query Error: {e}")
            return pd.DataFrame()
        finally:
            connection.close()
    else:
        return pd.DataFrame()


# ---- Custom CSS Styling for Police Theme ----
st.markdown(
    """
    <style>
    /* Main app background */
    .stApp {
        background-color: #0A192F;
        color: #FAFAFA;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background-color: #5BC0BE;
        padding: 10px;
        border-radius: 8px;
        color: black;  
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #77DD77;
    }

    /* Buttons */
    div.stButton > button {
        background-color: #5BC0BE;
        color: white;
        border-radius: 6px;
        border: none;
        font-weight: bold;
    }
    div.stButton > button:hover {
        background-color: #5BC0BE;
        color: #5BC0BE;
    }

    /* Headers */
    h1, h2, h3, h4 {
        color: #5BC0BE;
    }

    /* DataFrame headers */
    .dataframe thead th {
        background-color: #3A506B !important;
        color: #FAFAFA !important;
    }

    /* General text */
    p, label, span {
        color: #FAFAFA !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Streamlit UI

st. set_page_config(page_title="SecureCheck Police Dashboard", layout="wide")
st. title("🚔SecureCheck: Police Check Post Digital Ledger")
st.markdown ("Real-time monitoring and insights for law enforcement ")

#Show full table

st.header("Police Logs Overview")
query ="select * FROM police_logs"
data = fetch_data(query)
st.dataframe(data, use_container_width=True)

# Quick Metrics
st.header("📊Key Metrics")
      
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_stops = data.shape[0]
    st.metric("Total Police Stops", total_stops)
  
with col2:
    arrests = data[data['stop_outcome'].str.contains("arrest", case=False, na=False)].shape[0]
    st.metric("Total Arrests", arrests)

with col3:
    warnings = data[data['stop_outcome'].str.contains ("warning", case=False, na=False)].shape[0]
    st.metric("Total warnings", warnings)

with col4:
    drug_related = data[data['drugs_related_stop'] == 1].shape[0]
    st.metric("Drug Related Stops", drug_related)



#Advanced Queries
st.header ("Advanced Insights")

selected_query = st.selectbox("Select a Query to Run", [
"📈 Total Number of Police stops",
"🚫 Count of Stops by Violation Type",
"⚖️ Number of Arrests vs. warnings",
"👥 Average Age of Drivers Stopped",
"🔍 Top 5 Most Frequent Search: Types",
"🚻 Count of stops by Gender",
"🚨 Most Common Violation for Arrests",
"🚗 Top 10 vehicle numbers involved in drug-related stops",
"🔎 Vehicles most frequently searched",
"👶 Driver age group with the highest arrest rate",
"🌍 Gender distribution of drivers stopped in each country",
"🏳️ Race and gender combination with the highest search rate",
"⏰ Time of day with most traffic stops",
"⏳ Average stop duration by violation",
"🌙 Are stops during the night more likely to lead to arrests",
"🧾 Violations most associated with searches or arrests",
"🧒 Violations most common among younger drivers (<25)",
"🪶 Violations that rarely result in search or arrest",
"💉 Countries with highest rate of drug-related stops",
"📍 Arrest rate by country and violation",
"🧭 Country with the most stops where a search was conducted",
"📅 Yearly Breakdown of Stops and Arrests by Country",
"📊 Driver Violation Trends by Age and Race",
"🕐 Time Period Analysis",
"🚨 Violations with High Search and Arrest Rates",
"👮 Driver Demographics by Country",
"🏁 Top 5 Violations with Highest Arrest Rates",

])

query_map = {
"📈 Total Number of Police stops": "SELECT COUNT(*) AS total_stops FROM police_logs",
"🚫 Count of Stops by Violation Type": "SELECT violation, COUNT(*) AS count FROM police_logs GROUP BY violation ORDER BY count DESC",
"⚖️ Number of Arrests vs. warnings": "SELECT stop_outcome, COUNT(*) AS count FROM police_logs GROUP BY stop_outcome", 
"👥 Average Age of Drivers Stopped": "SELECT AVG(driver_age) AS average_age FROM police_logs",
"🔍 Top 5 Most Frequent Search: Types": "SELECT search_type, COUNT(*) AS frequency FROM police_logs WHERE search_type IS NOT NULL AND search_type != '' GROUP BY search_type ORDER BY frequency DESC LIMIT 5",
"🚻 Count of stops by Gender": "SELECT driver_gender, COUNT(*) As count FROM police_logs GROUP BY driver_gender",
"🚨 Most Common Violation for Arrests": "SELECT violation, COUNT(*) As count FROM police_logs WHERE stop_outcome LIKE '%arrest%' GROUP BY violation ORDER BY count DESC LIMIT 1",
"🚗 Top 10 vehicle numbers involved in drug-related stops": "SELECT vehicle_number, COUNT(*) AS drug_related_stops FROM police_logs WHERE drugs_related_stop = 1 GROUP BY vehicle_number ORDER BY drug_related_stops DESC LIMIT 10",
"🔎 Vehicles most frequently searched":"SELECT vehicle_number, COUNT(*) AS search_count FROM police_logs WHERE search_conducted = 1 GROUP BY vehicle_number ORDER BY search_count DESC LIMIT 10",
"👶 Driver age group with the highest arrest rate": "SELECT CASE WHEN driver_age < 25 THEN 'Under 25' WHEN driver_age BETWEEN 25 AND 40 THEN '25-40' WHEN driver_age BETWEEN 41 AND 60 THEN '41-60' ELSE '60+' END AS age_group,COUNT(*) AS total_stops,SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) AS arrests, ROUND(100.0 * SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS arrest_rate FROM police_logs GROUP BY age_group ORDER BY arrest_rate DESC",
"🌍 Gender distribution of drivers stopped in each country":"SELECT driver_gender, COUNT(*) AS total_stops FROM police_logs GROUP BY driver_gender ORDER BY total_stops DESC",
"🏳️ Race and gender combination with the highest search rate":"SELECT driver_race, driver_gender, COUNT(*) AS total_stops, SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) AS searches, ROUND(100.0 * SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS search_rate FROM police_logs GROUP BY driver_race, driver_gender ORDER BY search_rate DESC LIMIT 1",
"⏰ Time of day with most traffic stops":"SELECT HOUR(stop_time) AS hour_of_day, COUNT(*) AS stop_count FROM police_logs GROUP BY hour_of_day ORDER BY stop_count DESC LIMIT 1",
"⏳ Average stop duration by violation":"SELECT violation, AVG(stop_duration) AS avg_duration FROM police_logs GROUP BY violation ORDER BY avg_duration DESC",
"🌙 Are stops during the night more likely to lead to arrests":"SELECT CASE WHEN HOUR(stop_time) BETWEEN 20 AND 23 OR HOUR(stop_time) BETWEEN 0 AND 5 THEN 'Night' ELSE 'Day' END AS time_period, ROUND(100.0 * SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS arrest_rate FROM police_logs GROUP BY time_period",
"🧾 Violations most associated with searches or arrests":"SELECT violation,SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) AS searches,SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) AS arrests,   ROUND(100.0 * SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS search_rate,ROUND(100.0 * SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS arrest_rate FROM police_logs GROUP BY violation ORDER BY (searches + arrests) DESC LIMIT 10",
"🧒 Violations most common among younger drivers (<25)":"SELECT violation, COUNT(*) AS count_young_drivers FROM police_logs WHERE driver_age < 25 GROUP BY violation ORDER BY count_young_drivers DESC LIMIT 10",
"🪶 Violations that rarely result in search or arrest":"SELECT violation, COUNT(*) AS total_stops, SUM(CASE WHEN search_conducted = 1 OR stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) AS enforcement_actions, ROUND(100.0 * SUM(CASE WHEN search_conducted = 1 OR stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS action_rate FROM police_logs GROUP BY violation ORDER BY action_rate ASC",
"💉 Countries with highest rate of drug-related stops":"SELECT country_name, COUNT(*) AS total_stops,SUM(CASE WHEN violation LIKE '%drug%' THEN 1 ELSE 0 END) AS drug_stops,ROUND(100.0 * SUM(CASE WHEN violation LIKE '%drug%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS drug_stop_rate FROM police_logs GROUP BY country_name ORDER BY drug_stop_rate DESC",
"📍 Arrest rate by country and violation":"SELECT country_name, violation,ROUND(100.0 * SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS arrest_rate FROM police_logs GROUP BY country_name, violation ORDER BY arrest_rate DESC",
"🧭 Country with the most stops where a search was conducted":"SELECT country_name, COUNT(*) AS search_stops FROM police_logs WHERE search_conducted = 1 GROUP BY country_name ORDER BY search_stops DESC LIMIT 1",
"📅 Yearly Breakdown of Stops and Arrests by Country":"SELECT country_name, YEAR(stop_date) AS year, COUNT(*) AS total_stops, SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) AS arrests, ROUND(100.0 * SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS arrest_rate, RANK() OVER (PARTITION BY country_name ORDER BY COUNT(*) DESC) AS rank_in_country FROM police_logs GROUP BY country_name, year",
"📊 Driver Violation Trends by Age and Race":"SELECT p.driver_race, CASE WHEN p.driver_age < 25 THEN 'Under 25' WHEN p.driver_age BETWEEN 25 AND 40 THEN '25-40' ELSE '40+' END AS age_group, v.violation, COUNT(*) AS total_stops FROM police_logs AS p JOIN ( SELECT violation, COUNT(*) AS v_count FROM police_logs GROUP BY violation ) AS v ON p.violation = v.violation GROUP BY p.driver_race, age_group, v.violation ORDER BY total_stops DESC",
"🕐 Time Period Analysis":"SELECT YEAR(stop_date) AS year, MONTH(stop_date) AS month, HOUR(stop_time) AS hour, COUNT(*) AS total_stops FROM police_logs GROUP BY year, month, hour ORDER BY year, month, hour",
"🚨 Violations with High Search and Arrest Rates":"SELECT violation, ROUND(100.0 * SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS search_rate, ROUND(100.0 * SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS arrest_rate, RANK() OVER (ORDER BY (SUM(CASE WHEN search_conducted = 1 THEN 1 ELSE 0 END) + SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END)) DESC) AS risk_rank FROM police_logs GROUP BY violation ORDER BY risk_rank ASC LIMIT 10",
"👮 Driver Demographics by Country":"SELECT country_name, AVG(driver_age) AS avg_age, COUNT(DISTINCT driver_gender) AS gender_types, COUNT(DISTINCT driver_race) AS race_types, COUNT(*) AS total_drivers FROM police_logs GROUP BY country_name ORDER BY total_drivers DESC",
"🏁 Top 5 Violations with Highest Arrest Rates":"SELECT violation, COUNT(*) AS total_stops, SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) AS arrests, ROUND(100.0 * SUM(CASE WHEN stop_outcome LIKE '%arrest%' THEN 1 ELSE 0 END) / COUNT(*), 2) AS arrest_rate FROM police_logs GROUP BY violation ORDER BY arrest_rate DESC LIMIT 5",


}


if st.button ("Run Query"):
    result = fetch_data(query_map[selected_query])
    if not result.empty:
      st.write(result)
    else:
      st.warning("No results found for the selected, query-")

st.markdown("---")
st.markdown("Built with for Law Enforcement by SecureCheck")
st.header ("Custom Natural Language Filter")

st.markdown ("Fill in the details below to get a natural language prediction of the stop outcome based on existing data.")

st.header (" Add New Police Log & Predict Outcome and Violation")


# Input form for all fields (excluding outputs)
with st.form("new_log_form"):
    stop_date = st.date_input("Stop Date")
    stop_time = st.time_input("Stop Time")
    country_name = st.selectbox("Country Name", ["India", "USA","Canada"])
    driver_gender = st.selectbox("Driver Gender", ["Male", "Female"])
    driver_age = st.number_input ("Driver Age", min_value=16, max_value=100, value=27) 
    search_conducted = st.selectbox("Was a Search Conducted?", ["0", "1"])
    search_type = st.text_input ("Search Type")
    drugs_related_stop =st.selectbox("Was it Drug Related?", ["0", "1"])
    stop_duration = st.selectbox("Stop Duration", data['stop_duration'].dropna().unique())
    vehicle_number = st.text_input ("vehicle Number")
    timestamp = pd.Timestamp.now()



    st.markdown("""
    <style>
    /* 🎯 Only change the color of form submit buttons (like "Predict Stop Outcome & Violation") */
div[data-testid="stFormSubmitButton"] > button {
    background-color: #007BFF;   /* Police Blue */
    color: white;
    border-radius: 6px;
    border: none;
    font-weight: bold;
    padding: 10px 25px;
    font-size: 16px;
    transition: all 0.3s ease-in-out;
}

/* Hover effect */
div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #0056b3;   /* Darker blue */
    color: #ffffff;
    transform: scale(1.05);
}
</style>
""", unsafe_allow_html=True)


    submitted =st.form_submit_button("Predict Stop Outcome & Violation")


    if submitted:

         #Filter data for prediction
        filtered_data = data[
           (data['driver_gender'] == driver_gender) &
           (data['driver_age'] == driver_age) &
           (data['search_conducted'] == int(search_conducted)) &
           (data['stop_duration'] == stop_duration) &
           (data['drugs_related_stop'] == int(drugs_related_stop))
        ]

         #predict stop outcome 
        if not filtered_data.empty:
            predicted_outcome = filtered_data['stop_outcome'].mode()[0] 
            predicted_violation = filtered_data[ 'violation' ].mode()[0]
        else:
            predicted_outcome = "warning" #Default fallback
            predicted_violation = "speeding" # Default fallback


        # Natural Language summary

        search_text = "A search was conducted" if int (search_conducted) else "No search was conducted"
        drug_text = "was drug-related" if int (drugs_related_stop) else "was not drug-related"

        st.markdown(f"""
<div style="
    background-color:#112240;
    padding:20px;
    border-radius:10px;
    border-left:5px solid #5BC0BE;
    margin-top:20px;
">
<h4 style='color:#5BC0BE;'>🧾 Prediction Summary</h4>
<p style='font-size:16px; color:#FFFFFF;'>
<strong>Predicted Violation:</strong> {predicted_violation}<br>
<strong>Predicted Stop Outcome:</strong> {predicted_outcome}<br><br>

A {driver_age}-year-old <strong>{driver_gender}</strong> driver in <strong>{country_name}</strong> 
was stopped at <strong>{stop_time.strftime('%I:%M %p')}</strong> on <strong>{stop_date}</strong>. 
{search_text} and the stop {drug_text}.<br><br>

<strong>Stop Duration:</strong> {stop_duration}<br>
<strong>Vehicle Number:</strong> {vehicle_number}
</p>
</div>
""", unsafe_allow_html=True)

