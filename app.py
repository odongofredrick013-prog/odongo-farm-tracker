import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(page_title="Odongo's Farm", page_icon="🐔")

# --- SAVE TO EXCEL FUNCTION ---
def save_to_excel(sheet_name, data_dict):
    file = "farm_data.xlsx"
    data_dict["Date"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    new_df = pd.DataFrame([data_dict])
    if os.path.exists(file):
        try:
            old_df = pd.read_excel(file, sheet_name=sheet_name)
            combined = pd.concat([old_df, new_df], ignore_index=True)
        except:
            combined = new_df
    else:
        combined = new_df
    # Save all sheets together
    if os.path.exists(file):
        with pd.ExcelWriter(file, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
            combined.to_excel(writer, sheet_name=sheet_name, index=False)
    else:
        with pd.ExcelWriter(file, engine="openpyxl") as writer:
            combined.to_excel(writer, sheet_name=sheet_name, index=False)

# --- LOGIN PAGE ALONE ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("🐔 ODONGO'S FARM TRACKER")
    st.write("Owned by: Odongo Enterprises | Langata Rongai")
    st.write("---")
    st.subheader("🔐 Login")
    password = st.text_input("Enter Password:", type="password")
    if st.button("Login"):
        if password == "farm123":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Wrong password! Try again")
    st.stop()  # <-- STOPS HERE, nothing else shows until login

# --- AFTER LOGIN - DASHBOARD WITH NAVIGATION ---
st.sidebar.title("🐔 ODONGO'S FARM")
st.sidebar.write("Welcome, Boss!")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

menu = st.sidebar.radio("Navigation", ["🏠 Home / Dashboard", "🥚 Add Eggs", "🥛 Add Milk", "🌽 Add Feed Cost", "💰 Add Sale", "📊 View My Excel Data"])

if menu == "🏠 Home / Dashboard":
    st.title("🏠 Dashboard")
    st.write("Choose from the left side menu to add data.")
    st.success("All your data is now saving to farm_data.xlsx in your folder!")
    if os.path.exists("farm_data.xlsx"):
        st.info("✅ Excel file exists! Your data is safe.")

if menu == "🥚 Add Eggs":
    st.title("🥚 Add Eggs")
    eggs = st.number_input("How many eggs?", 0)
    if st.button("Save Eggs"):
        save_to_excel("Eggs", {"Eggs": eggs})
        st.success(f"Saved {eggs} eggs to Excel!")

if menu == "🥛 Add Milk":
    st.title("🥛 Add Milk")
    milk = st.number_input("How many litres?", 0.0)
    if st.button("Save Milk"):
        save_to_excel("Milk", {"Litres": milk})
        st.success(f"Saved {milk}L milk to Excel!")

if menu == "🌽 Add Feed Cost":
    st.title("🌽 Add Feed Cost")
    item = st.text_input("Feed name? e.g Layers Mash")
    cost = st.number_input("Cost KES", 0)
    if st.button("Save Feed Cost"):
        save_to_excel("Feed", {"Item": item, "Cost KES": cost})
        st.success(f"Saved {item} - KES {cost} to Excel!")

if menu == "💰 Add Sale":
    st.title("💰 Add Sale")
    what = st.text_input("What did you sell?")
    amount = st.number_input("Amount KES", 0)
    if st.button("Save Sale"):
        save_to_excel("Sales", {"Item": what, "Amount KES": amount})
        st.success(f"Saved sale {what} - KES {amount} to Excel!")

if menu == "📊 View My Excel Data":
    st.title("📊 My Saved Data")
    if os.path.exists("farm_data.xlsx"):
        xls = pd.ExcelFile("farm_data.xlsx")
        for sheet in xls.sheet_names:
            st.subheader(sheet)
            st.dataframe(pd.read_excel("farm_data.xlsx", sheet_name=sheet))
    else:
        st.warning("No data yet. Add some eggs/milk first!")