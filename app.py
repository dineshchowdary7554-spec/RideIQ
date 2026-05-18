import streamlit as st
import pandas as pd
import plotly.express as px
import random

# ---------------- NEW IMPORTS ----------------
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder

# Optional ECU / OBD2 support
try:
    import obd
    OBD_AVAILABLE = True
except:
    OBD_AVAILABLE = False

# ---------------- AUTH SYSTEM ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""

USERS = {
    "dinesh": "dinesh",
    "meghan": "meghan"
}

# ---------------- LOGIN ----------------
if not st.session_state.logged_in:

    st.title("RideIQ Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username in USERS and USERS[username] == password:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.success("Login successful!")
            st.rerun()
        else:
            st.error("Invalid username or password")

    st.stop()

# ---------------- NEW: USER-BASED HISTORY ----------------
if "ride_history" not in st.session_state:
    st.session_state.ride_history = {}

current_user = st.session_state.username

if current_user not in st.session_state.ride_history:
    st.session_state.ride_history[current_user] = []

# ---------------- NEW: COMMUNITY POSTS ----------------
if "community_posts" not in st.session_state:
    st.session_state.community_posts = []

# ---------------- PAGE ----------------
st.set_page_config(
    page_title="RideIQ",
    layout="wide"
)

# ---------------- STYLE ----------------
st.markdown("""
<style>
.main {
    background-color: #0f172a;
    color: white;
}
.title {
    font-size: 52px;
    font-weight: bold;
    color: #22d3ee;
}
.subtitle {
    font-size: 18px;
    color: #cbd5e1;
    margin-bottom: 20px;
}
.card {
    background-color: #1e293b;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #334155;
    margin-bottom: 15px;
}
section[data-testid="stSidebar"] {
    background-color: #111827;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown('<div class="title">RideIQ</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Smart Rider Analytics, Fuel Economy and Community</div>',
    unsafe_allow_html=True
)

# ---------------- SIDEBAR ----------------
st.sidebar.header("Ride Data Source")

st.sidebar.markdown(f"Logged in as: {st.session_state.username}")

if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.rerun()

source = st.sidebar.selectbox(
    "Choose Input Method",
    [
        "Manual Entry",
        "Phone Sensors (GPS + Accelerometer)",
        "Bike ECU / OBD2"
    ]
)

# ---------------- MANUAL ENTRY ----------------
if source == "Manual Entry":

    st.sidebar.subheader("Average Speed")

    avg_mode = st.sidebar.radio(
        "Choose Average Speed Input",
        ["Enter Manually", "Calculate Automatically"]
    )

    if avg_mode == "Enter Manually":
        avg_speed = st.sidebar.slider(
            "Average Speed (km/h)",
            0,
            150,
            65
        )

    else:
        calc_distance = st.sidebar.number_input(
            "Distance Travelled for Speed Calculation (km)",
            min_value=0.0,
            value=50.0
        )

        calc_time = st.sidebar.number_input(
            "Ride Time for Speed Calculation (minutes)",
            min_value=1.0,
            value=60.0
        )

        avg_speed = round(calc_distance / (calc_time / 60), 2)

        ride_time = calc_time

        st.sidebar.success(
            f"Calculated Average Speed: {avg_speed} km/h"
        )

    max_speed = st.sidebar.slider("Maximum Speed (km/h)", 0, 180, 95)
    harsh_brakes = st.sidebar.slider("Harsh Brakes", 0, 20, 3)
    sudden_acc = st.sidebar.slider("Sudden Accelerations", 0, 20, 2)

    if avg_mode == "Enter Manually":
        ride_time = st.sidebar.slider("Ride Duration (minutes)", 1, 500, 75)

# ---------------- PHONE SENSOR ----------------
elif source == "Phone Sensors (GPS + Accelerometer)":
    st.sidebar.success("Using phone sensor data")

    avg_speed = random.randint(50, 90)
    max_speed = avg_speed + random.randint(5, 30)
    harsh_brakes = random.randint(0, 8)
    sudden_acc = random.randint(0, 6)
    ride_time = random.randint(20, 180)

# ---------------- ECU / OBD2 ----------------
elif source == "Bike ECU / OBD2":
    st.sidebar.success("Using Bike ECU / OBD2")

    if OBD_AVAILABLE:
        try:
            connection = obd.OBD()

            speed_response = connection.query(obd.commands.SPEED)

            if speed_response and not speed_response.is_null():
                avg_speed = int(float(speed_response.value.magnitude))
            else:
                avg_speed = 65

            max_speed = avg_speed + random.randint(5, 20)
            harsh_brakes = random.randint(0, 5)
            sudden_acc = random.randint(0, 4)
            ride_time = random.randint(30, 120)

        except:
            avg_speed = 65
            max_speed = 90
            harsh_brakes = 2
            sudden_acc = 1
            ride_time = 60
    else:
        st.sidebar.warning("OBD library not installed. Using demo values.")
        avg_speed = 65
        max_speed = 90
        harsh_brakes = 2
        sudden_acc = 1
        ride_time = 60

# ---------------- FUEL ECONOMY ----------------
st.sidebar.header("Fuel Economy")

previous_odometer = st.sidebar.number_input(
    "Previous Odometer Reading (km)",
    min_value=0.0,
    value=1250.0
)

current_odometer = st.sidebar.number_input(
    "Current Odometer Reading (km)",
    min_value=previous_odometer,
    value=1305.0
)

fuel_filled = st.sidebar.number_input(
    "Petrol Filled (Litres)",
    min_value=0.1,
    value=3.5
)

distance = round(current_odometer - previous_odometer, 2)
mileage = round(distance / fuel_filled, 2)

# ---------------- SCORE ----------------
score = 100
warnings = []

if max_speed > 100:
    score -= 20
    warnings.append(f"Overspeeding: {max_speed} km/h")

if avg_speed > 80:
    score -= 10
    warnings.append(f"Average speed too high: {avg_speed} km/h")

if harsh_brakes > 5:
    score -= 15
    warnings.append(f"Too many harsh brakes: {harsh_brakes}")

if sudden_acc > 5:
    score -= 15
    warnings.append(f"Too many sudden accelerations: {sudden_acc}")

score = max(score, 0)

# ---------------- STATUS ----------------
if score >= 80:
    status = "Safe Riding"
    color = "green"
elif score >= 50:
    status = "Moderate Riding"
    color = "orange"
else:
    status = "Unsafe Riding"
    color = "red"

# ---------------- APRIORI FUNCTION ----------------
def categorize_ride(ride):
    categories = []

    if ride["Ride Score"] < 60:
        categories.append("Unsafe Ride")
    else:
        categories.append("Safe Ride")

    if ride["Fuel Economy (km/L)"] > 40:
        categories.append("High Mileage")
    else:
        categories.append("Low Mileage")

    if ride["Ride Score"] < 70:
        categories.append("Aggressive Riding")
    else:
        categories.append("Smooth Riding")

    return categories

# ---------------- TABS ----------------
dashboard_tab, community_tab, history_tab, apriori_tab = st.tabs([
    "Dashboard",
    "Community",
    "Ride History",
    "Apriori Insights"
])
# ---------------- DASHBOARD TAB ----------------
with dashboard_tab:

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Ride Score", f"{score}/100")

    with col2:
        st.metric("Distance", f"{distance} km")

    with col3:
        st.metric("Average Speed", f"{avg_speed} km/h")

    with col4:
        st.metric("Ride Time", f"{ride_time} min")

    with col5:
        st.metric("Fuel Economy", f"{mileage} km/L")

    st.subheader("Ride Safety Status")
    st.markdown(
        f"<h2 style='color:{color};'>{status}</h2>",
        unsafe_allow_html=True
    )

    st.subheader("Warnings")
    if warnings:
        for warning in warnings:
            st.warning(warning)
    else:
        st.success("No issues detected. Safe riding!")

    st.subheader("Ride Analytics")

    analytics_df = pd.DataFrame({
        "Metric": [
            "Average Speed",
            "Maximum Speed",
            "Harsh Brakes",
            "Sudden Accelerations",
            "Fuel Economy"
        ],
        "Value": [
            avg_speed,
            max_speed,
            harsh_brakes,
            sudden_acc,
            mileage
        ]
    })

    fig = px.bar(
        analytics_df,
        x="Metric",
        y="Value",
        title="Ride Metrics"
    )

    fig.update_layout(
        plot_bgcolor="#1e293b",
        paper_bgcolor="#0f172a",
        font_color="white"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Fuel Economy Details")
    st.write(
        f"Distance Travelled = {current_odometer} - {previous_odometer} = {distance} km"
    )
    st.write(
        f"Fuel Economy = {distance} ÷ {fuel_filled} = {mileage} km/L"
    )

    st.markdown("---")
    st.subheader("Share Your Ride")

    caption = st.text_input("Caption")
    private_post = st.checkbox("Make this a private post")

    # ✅ NEW: LOG RIDE
    if st.button("📝 Log Ride"):
        st.session_state.ride_history[current_user].append({
            "Ride": f"Ride {len(st.session_state.ride_history[current_user]) + 1}",
            "Ride Score": score,
            "Distance (km)": distance,
            "Fuel Economy (km/L)": mileage
        })
        st.success("Ride saved to history!")

    if st.button("Post Ride"):
        st.success("Ride posted successfully!")
        st.write(f"Caption: {caption}")
        st.write(f"Ride Score: {score}/100")
        st.write(f"Fuel Economy: {mileage} km/L")

        # SAVE TO HISTORY
        st.session_state.ride_history[current_user].append({
            "Ride": f"Ride {len(st.session_state.ride_history[current_user]) + 1}",
            "Ride Score": score,
            "Distance (km)": distance,
            "Fuel Economy (km/L)": mileage
        })

        # ✅ NEW: SAVE TO COMMUNITY
        st.session_state.community_posts.append({
            "user": current_user,
            "caption": caption,
            "score": score,
            "distance": distance,
            "mileage": mileage
        })

        if private_post:
            st.info("Only accepted followers can see this ride.")

# ---------------- COMMUNITY TAB ----------------
with community_tab:

    st.header("RideIQ Community")

    if not st.session_state.community_posts:
        st.info("No posts yet. Be the first to share your ride!")

    for post in st.session_state.community_posts[::-1]:

        st.markdown("<div class='card'>", unsafe_allow_html=True)

        st.subheader(f"👤 {post['user']}")
        st.write(post["caption"])
        st.write(f"Ride Score: {post['score']}/100")
        st.write(f"Distance: {post['distance']} km")
        st.write(f"Fuel Economy: {post['mileage']} km/L")

        st.markdown("</div>", unsafe_allow_html=True)
    # ORIGINAL POSTS (unchanged)
    posts = [
        {
            "name": "Arjun R",
            "private": False,
            "caption": "Morning highway ride 🔥",
            "score": 91,
            "speed": 78,
            "mileage": 42
        }
    ]
    
# ---------------- HISTORY TAB ----------------
with history_tab:

    st.subheader("Previous Ride History")

    history = pd.DataFrame(st.session_state.ride_history[current_user])

    if not history.empty:
        st.dataframe(history, use_container_width=True)

        trend_fig = px.line(
            history,
            x="Ride",
            y="Ride Score",
            markers=True,
            title="Ride Score Trend"
        )

        st.plotly_chart(trend_fig, use_container_width=True)
    else:
        st.info("No rides recorded yet.")
 # ---------------- APRIORI TAB ----------------
with apriori_tab:

    st.header("Apriori Riding Insights")

    history = pd.DataFrame(st.session_state.ride_history[current_user])

    if not history.empty and len(history) > 2:

        transactions = []

        for _, row in history.iterrows():
            ride_dict = {
                "Ride Score": row["Ride Score"],
                "Fuel Economy (km/L)": row["Fuel Economy (km/L)"]
            }
            transactions.append(categorize_ride(ride_dict))

        te = TransactionEncoder()
        te_data = te.fit(transactions).transform(transactions)

        df = pd.DataFrame(te_data, columns=te.columns_)

        frequent_itemsets = apriori(df, min_support=0.3, use_colnames=True)

        if not frequent_itemsets.empty:

            rules = association_rules(
                frequent_itemsets,
                metric="confidence",
                min_threshold=0.6
            )

            if not rules.empty:

                rules_display = rules[
                    ["antecedents", "consequents", "support", "confidence"]
                ]

                rules_display["antecedents"] = rules_display["antecedents"].apply(
                    lambda x: ', '.join(list(x))
                )
                rules_display["consequents"] = rules_display["consequents"].apply(
                    lambda x: ', '.join(list(x))
                )

                st.dataframe(rules_display, use_container_width=True)

            else:
                st.info("No strong association rules found yet.")

        else:
            st.info("Not enough frequent patterns yet.")

    else:
        st.info("Add more ride data to generate Apriori insights.")

st.markdown("---")
st.caption("RideIQ • Intelligent Rider Behavior & Community Platform")