# ======================================================
# SMART FIRE DETECTION & INCIDENT REPORTING SYSTEM
# Complete Integrated Web Application
# ======================================================

import streamlit as st
import numpy as np
import pandas as pd
import sqlite3
import datetime
import plotly.graph_objects as go
from PIL import Image
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

st.set_page_config(page_title="Smart Fire Detection System", layout="wide")

# ======================================================
# DATABASE SETUP
# ======================================================

conn = sqlite3.connect("incidents.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    fire_detected INTEGER,
    confidence REAL,
    severity TEXT,
    risk_score REAL,
    risk_level TEXT
)
""")
conn.commit()

# ======================================================
# SIMULATED FIRE IMAGE MODEL
# ======================================================

def fire_image_model(image):
    # Simulated prediction
    confidence = np.random.uniform(70, 99)
    fire_detected = 1 if confidence > 80 else 0
    return fire_detected, confidence

# ======================================================
# NLP MODEL TRAINING (Simple Built-in)
# ======================================================

texts = [
    "small smoke detected",
    "minor spark in panel",
    "heavy smoke near warehouse",
    "large flames visible",
    "fire spreading rapidly",
    "electrical short circuit"
]

labels = ["Low", "Low", "Medium", "High", "High", "Medium"]

vectorizer = TfidfVectorizer()
X_text = vectorizer.fit_transform(texts)

nlp_model = LogisticRegression()
nlp_model.fit(X_text, labels)

def predict_severity(text):
    vec = vectorizer.transform([text])
    prediction = nlp_model.predict(vec)[0]
    return prediction

# ======================================================
# RISK MODEL (Synthetic Training)
# ======================================================

np.random.seed(42)
X_risk = np.random.rand(500, 5)
y_risk = np.random.randint(0, 4, 500)

risk_model = RandomForestClassifier()
risk_model.fit(X_risk, y_risk)

def calculate_risk(fire, confidence, severity, temp, smoke):
    severity_map = {"Low": 0, "Medium": 1, "High": 2}
    input_data = np.array([[fire, confidence/100,
                            severity_map[severity],
                            temp/100, smoke/100]])
    risk_class = risk_model.predict(input_data)[0]
    risk_score = (risk_class + 1) * 25
    levels = ["Low", "Medium", "High", "Critical"]
    return risk_score, levels[risk_class]

# ======================================================
# UI DESIGN
# ======================================================

st.markdown(
    """
    <style>
    body {background-color: #111;}
    .stButton>button {background-color: #ff4b4b; color:white;}
    </style>
    """,
    unsafe_allow_html=True
)

st.title("🔥 Smart Fire Detection & Incident Reporting System")

menu = st.sidebar.selectbox("Navigation", ["Live Detection", "Dashboard", "Incident Logs"])

# ======================================================
# LIVE DETECTION PAGE
# ======================================================

if menu == "Live Detection":

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📷 Upload CCTV Image")
        uploaded_file = st.file_uploader("Upload Image", type=["jpg", "png", "jpeg"])
        if uploaded_file:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_column_width=True)

    with col2:
        st.subheader("📝 Fire Alert Text")
        alert_text = st.text_area("Enter fire alert description")

        temperature = st.slider("🌡 Temperature (°C)", 20, 100, 50)
        smoke_level = st.slider("💨 Smoke Level (%)", 0, 100, 30)

        if st.button("🚨 Analyze Incident"):

            if uploaded_file and alert_text:

                fire_detected, confidence = fire_image_model(image)
                severity = predict_severity(alert_text)
                risk_score, risk_level = calculate_risk(
                    fire_detected, confidence, severity,
                    temperature, smoke_level
                )

                st.subheader("🔍 Detection Results")

                st.write(f"🔥 Fire Detected: {'YES' if fire_detected else 'NO'}")
                st.write(f"📊 Confidence: {confidence:.2f}%")
                st.write(f"📝 Text Severity: {severity}")
                st.write(f"⚠ Risk Level: {risk_level}")
                st.write(f"📈 Risk Score: {risk_score}/100")

                # Risk Gauge
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=risk_score,
                    title={'text': "Risk Score"},
                    gauge={'axis': {'range': [0, 100]}}
                ))
                st.plotly_chart(fig)

                # Save to DB
                c.execute("""
                    INSERT INTO incidents (timestamp, fire_detected, confidence, severity, risk_score, risk_level)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    str(datetime.datetime.now()),
                    fire_detected,
                    confidence,
                    severity,
                    risk_score,
                    risk_level
                ))
                conn.commit()

# ======================================================
# DASHBOARD PAGE
# ======================================================

elif menu == "Dashboard":

    st.subheader("📊 Incident Analytics")

    df = pd.read_sql_query("SELECT * FROM incidents", conn)

    if not df.empty:

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Incidents", len(df))

        with col2:
            high_risk = df[df["risk_level"] == "Critical"].shape[0]
            st.metric("Critical Alerts", high_risk)

        st.bar_chart(df["risk_score"])

    else:
        st.info("No incidents recorded yet.")

# ======================================================
# INCIDENT LOGS PAGE
# ======================================================

elif menu == "Incident Logs":

    st.subheader("📁 Incident History")

    df = pd.read_sql_query("SELECT * FROM incidents", conn)

    if not df.empty:
        st.dataframe(df)
    else:
        st.info("No logs available.")