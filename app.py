import streamlit as st
import sqlite3
import pandas as pd
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv 

# 1. Load the API Key
load_dotenv() 
API_KEY = "AIzaSyCoy9iJg6JrzS2MZBpUWtUYignLtsqUk3A"
print(API_KEY) 

def get_llm():
    if not API_KEY:
        st.error("API Key not found!")
        st.stop()
    return ChatGoogleGenerativeAI(
        # Use models/gemini-1.5-flash or try gemini-pro
        model="models/gemini-1.5-flash",  # Added "models/" prefix
        google_api_key=API_KEY,
        temperature=0.1
    )

st.set_page_config(page_title="Churn Predictor Pro", layout="centered")

# 2. Unified Database Initialization (All 7 columns)
def init_db():
    conn = sqlite3.connect('subscriptions.db')
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS users")
    cursor.execute('''CREATE TABLE users 
                     (user_id TEXT PRIMARY KEY, customer_name TEXT, login_freq INTEGER, 
                      tickets INTEGER, days_since_last_login INTEGER, plan TEXT, spend REAL)''')
    
    large_sample = [
        ('USR_101', 'Alice', 2, 5, 28, 'Premium', 49.99),
        ('USR_102', 'Bob', 25, 0, 1, 'Basic', 9.99),
        ('USR_103', 'Charlie', 5, 8, 15, 'Premium', 49.99),
        ('USR_1234', 'Hemanth', 2, 5, 28, 'Premium', 49.99)
    ]
    cursor.executemany("INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?)", large_sample)
    conn.commit()
    conn.close()

# 3. Unified Data Scout
def data_scout_fetch(user_id):
    conn = sqlite3.connect('subscriptions.db')
    try:
        query = f"SELECT * FROM users WHERE user_id='{user_id}'"
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df.to_dict(orient='records')[0] if not df.empty else None
    except Exception as e:
        conn.close()
        st.error(f"Database error: {str(e)}")
        return None

# --- APP UI ---
st.title("🛡️ Agentic Churn Predictor")

if "step" not in st.session_state:
    st.session_state.step = 1
    init_db()

steps = ["Data Collection", "Risk Analysis", "Retention Strategy", "Final Prediction"]
st.progress(st.session_state.step / 4)

if st.session_state.step == 1:
    st.header("Step 1: Automated Data Scouting")
    user_to_check = st.text_input("Enter User ID to Monitor", value="USR_1234")
    if st.button("Begin Automated Fetch"):
        user_data = data_scout_fetch(user_to_check)
        if user_data:
            st.session_state.raw_data = user_data
            st.session_state.step = 2
            st.rerun()
        else:
            st.error("User not found.")

elif st.session_state.step == 2:
    st.header("Step 2: Behavioral Risk Analysis")
    st.write("Analyzing:", st.session_state.raw_data)
    if st.button("Analyze Behavior"):
        try:
            llm = get_llm()
            prompt = f"Analyze this user for churn risk: {st.session_state.raw_data}. Provide risk score 0-100 and reason."
            response = llm.invoke([HumanMessage(content=prompt)])
            st.session_state.analysis_results = response.content
            st.session_state.step = 3
            st.rerun()
        except Exception as e:
            st.error(f"Error during analysis: {str(e)}")
            st.info("Try one of these model names: 'gemini-pro', 'models/gemini-pro', 'gemini-1.5-pro'")

elif st.session_state.step == 3:
    st.header("Step 3: Retention Strategy")
    st.write(st.session_state.analysis_results)
    if st.button("Generate Strategy"):
        try:
            llm = get_llm()
            prompt = f"Based on: {st.session_state.analysis_results}, suggest one retention offer."
            response = llm.invoke([HumanMessage(content=prompt)])
            st.session_state.final_strategy = response.content
            st.session_state.step = 4
            st.rerun()
        except Exception as e:
            st.error(f"Error generating strategy: {str(e)}")

elif st.session_state.step == 4:
    st.header("🎯 Final Prediction Result")
    st.write(st.session_state.final_strategy)
    if st.button("Restart"):
        st.session_state.step = 1
        st.rerun()