import streamlit as st
import pandas as pd
from datetime import datetime, date
import os

st.set_page_config(page_title="Odongo's Farm", layout="wide")
FILE = "farm_data.xlsx"

# --- LOGIN ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if not st.session_state.logged_in:
    st.title("🐔 ODONGO'S FARM")
    pwd = st.text_input("Enter Password", type="password")
    if st.button("Login"):
        if pwd == "farm123":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Wrong password")
    st.stop()

# --- LOAD / SAVE ---
def load(sheet):
    if os.path.exists(FILE):
        try:
            return pd.read_excel(FILE, sheet_name=sheet)
        except:
            return pd.DataFrame()
    return pd.DataFrame()

def save(sheet, df):
    if os.path.exists(FILE):
        with pd.ExcelWriter(FILE, engine="openpyxl", mode="a", if_sheet_exists="replace") as w:
            df.to_excel(w, sheet_name=sheet, index=False)
    else:
        with pd.ExcelWriter(FILE, engine="openpyxl") as w:
            df.to_excel(w, sheet_name=sheet, index=False)

livestock_df = load("Livestock")
crops_df = load("Crops")
eggs_df = load("Eggs")
milk_df = load("Milk")
feed_df = load("Feed")
sales_df = load("Sales")
expenses_df = load("Expenses")
income_df = load("Income")
vacc_df = load("Vaccinations")

# --- SIDEBAR ---
st.sidebar.title("🐔 ODONGO'S FARM")
st.sidebar.write("Welcome, Boss!")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

menu = st.sidebar.radio("Navigation", ["🏠 Home / Dashboard", "🐔 Livestock / Poultry", "🌱 Crops", "🥚 Add Eggs", "🥛 Add Milk", "🌾 Add Feed Cost", "💰 Add Sale", "💸 Add Expense", "💰 Add Income", "💉 Add Vaccination", "📊 Report / Profit", "📅 Daily Report", "📁 View All Data"])

# --- TOTALS ---
total_sales = sales_df["Amount KES"].sum() if "Amount KES" in sales_df.columns and len(sales_df)>0 else 0
total_feed = feed_df["Cost KES"].sum() if "Cost KES" in feed_df.columns and len(feed_df)>0 else 0
total_inc = income_df["Amount KES"].sum() if "Amount KES" in income_df.columns and len(income_df)>0 else 0
total_exp = expenses_df["Amount KES"].sum() if "Amount KES" in expenses_df.columns and len(expenses_df)>0 else 0
total_income_all = total_sales + total_inc
total_expense_all = total_feed + total_exp
profit_all = total_income_all - total_expense_all
total_eggs = eggs_df["Eggs"].sum() if "Eggs" in eggs_df.columns and len(eggs_df)>0 else 0
total_milk = milk_df["Litres"].sum() if "Litres" in milk_df.columns and len(milk_df)>0 else 0

# --- 1. DASHBOARD ---
if menu == "🏠 Home / Dashboard":
    st.title("🏠 Dashboard")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Income", f"{total_income_all:,.0f} KES")
    c2.metric("Total Expenses", f"{total_expense_all:,.0f} KES")
    c3.metric("PROFIT / LOSS", f"{profit_all:,.0f} KES")
    c4.metric("Eggs / Milk", f"{total_eggs:.0f} / {total_milk:.0f} L")

    st.subheader("📈 Profit & Loss - Income vs Expenses")
    if len(sales_df)>0 or len(feed_df)>0 or len(income_df)>0 or len(expenses_df)>0:
        # Build daily income
        inc_list = []
        if len(sales_df)>0 and "Amount KES" in sales_df.columns:
            s = sales_df.copy(); s["Date"] = pd.to_datetime(s["Date"]).dt.date; inc_list.append(s[["Date","Amount KES"]].rename(columns={"Amount KES":"Income"}))
        if len(income_df)>0 and "Amount KES" in income_df.columns:
            ii = income_df.copy(); ii["Date"] = pd.to_datetime(ii["Date"]).dt.date; inc_list.append(ii[["Date","Amount KES"]].rename(columns={"Amount KES":"Income"}))
        exp_list = []
        if len(feed_df)>0 and "Cost KES" in feed_df.columns:
            f = feed_df.copy(); f["Date"] = pd.to_datetime(f["Date"]).dt.date; exp_list.append(f[["Date","Cost KES"]].rename(columns={"Cost KES":"Expenses"}))
        if len(expenses_df)>0 and "Amount KES" in expenses_df.columns:
            ee = expenses_df.copy(); ee["Date"] = pd.to_datetime(ee["Date"]).dt.date; exp_list.append(ee[["Date","Amount KES"]].rename(columns={"Amount KES":"Expenses"}))
        inc_all = pd.concat(inc_list).groupby("Date")["Income"].sum().reset_index() if inc_list else pd.DataFrame(columns=["Date","Income"])
        exp_all = pd.concat(exp_list).groupby("Date")["Expenses"].sum().reset_index() if exp_list else pd.DataFrame(columns=["Date","Expenses"])
        if len(inc_all)>0 and len(exp_all)>0:
            m = pd.merge(inc_all, exp_all, on="Date", how="outer").fillna(0)
        elif len(inc_all)>0:
            m = inc_all; m["Expenses"] = 0
        else:
            m = exp_all; m["Income"] = 0
        m["Profit"] = m["Income"] - m["Expenses"]
        m = m.sort_values("Date")
        st.bar_chart(m.set_index("Date")[["Income","Expenses"]])
        st.line_chart(m.set_index("Date")[["Profit"]])
        st.dataframe(m)
    else:
        st.info("No income/expense data yet")

    st.subheader("🥚 Eggs Chart")
    if len(eggs_df)>0:
        e = eggs_df.copy(); e["Date"] = pd.to_datetime(e["Date"]).dt.date; st.bar_chart(e.groupby("Date")["Eggs"].sum())
    st.subheader("🥛 Milk Chart")
    if len(milk_df)>0:
        mm = milk_df.copy(); mm["Date"] = pd.to_datetime(mm["Date"]).dt.date; st.bar_chart(mm.groupby("Date")["Litres"].sum())

    st.subheader("💉 Vaccination Days")
    if len(vacc_df)>0 and "Next Date" in vacc_df.columns:
        vacc_df["Next Date"] = pd.to_datetime(vacc_df["Next Date"]).dt.date
        today = date.today()
        vacc_df["Days Left"] = (vacc_df["Next Date"] - today).apply(lambda x: x.days)
        st.dataframe(vacc_df)
        over = vacc_df[vacc_df["Days Left"]<0]
        soon = vacc_df[(vacc_df["Days Left"]>=0) & (vacc_df["Days Left"]<=7)]
        if len(over)>0: st.error(f"⚠️ OVERDUE: {len(over)} vaccinations!")
        if len(soon)>0:
            st.warning(f"⏰ DUE SOON (7 days): {len(soon)}")
            for _,r in soon.iterrows(): st.write(f"• {r.get('Animal','')} - {r.get('Vaccine','')} in {r['Days Left']} days ({r['Next Date']})")
        if len(over)==0 and len(soon)==0: st.success("✅ No vaccinations due in 7 days")
    else:
        st.info("No vaccinations yet. Go to Add Vaccination.")

    st.subheader("🐔 Livestock"); st.dataframe(livestock_df)
    st.subheader("🌱 Crops"); st.dataframe(crops_df)
    st.subheader("🥚 Eggs"); st.dataframe(eggs_df)
    st.subheader("🥛 Milk"); st.dataframe(milk_df)
    st.subheader("🌾 Feed"); st.dataframe(feed_df)
    st.subheader("💰 Sales"); st.dataframe(sales_df)

# --- 2. LIVESTOCK ---
elif menu == "🐔 Livestock / Poultry":
    st.title("🐔 Livestock / Poultry")
    typ = st.selectbox("Type", ["Chickens", "Cows", "Goats", "Sheep", "Pigs", "Ducks"])
    count = st.number_input("How many?", min_value=0)
    notes = st.text_input("Notes / Breed")
    if st.button("Save Livestock"):
        new = pd.DataFrame([{"Type": typ, "Count": count, "Notes": notes, "Date": datetime.now()}])
        save("Livestock", pd.concat([livestock_df, new], ignore_index=True)); st.success("Saved!"); st.rerun()
    st.dataframe(livestock_df)

# --- 3. CROPS ---
elif menu == "🌱 Crops":
    st.title("🌱 Crops")
    crop = st.text_input("Crop Name e.g. Maize, Beans")
    acres = st.number_input("Acres", min_value=0.0)
    status = st.selectbox("Status", ["Planted", "Growing", "Harvested"])
    if st.button("Save Crop"):
        new = pd.DataFrame([{"Crop": crop, "Acres": acres, "Status": status, "Date": datetime.now()}])
        save("Crops", pd.concat([crops_df, new], ignore_index=True)); st.success("Saved!"); st.rerun()
    st.dataframe(crops_df)

# --- 4. EGGS ---
elif menu == "🥚 Add Eggs":
    st.title("🥚 Add Eggs Collected Today")
    n = st.number_input("Eggs", min_value=0)
    if st.button("Save Eggs"):
        new = pd.DataFrame([{"Eggs": n, "Date": datetime.now()}])
        save("Eggs", pd.concat([eggs_df, new], ignore_index=True)); st.success("Saved!"); st.rerun()
    st.dataframe(eggs_df)

# --- 5. MILK ---
elif menu == "🥛 Add Milk":
    st.title("🥛 Add Milk Collected Today")
    n = st.number_input("Litres", min_value=0)
    if st.button("Save Milk"):
        new = pd.DataFrame([{"Litres": n, "Date": datetime.now()}])
        save("Milk", pd.concat([milk_df, new], ignore_index=True)); st.success("Saved!"); st.rerun()
    st.dataframe(milk_df)

# --- 6. FEED ---
elif menu == "🌾 Add Feed Cost":
    st.title("🌾 Add Feed Cost")
    item = st.text_input("Item")
    cost = st.number_input("Cost KES", min_value=0)
    if st.button("Save Feed"):
        new = pd.DataFrame([{"Item": item, "Cost KES": cost, "Date": datetime.now()}])
        save("Feed", pd.concat([feed_df, new], ignore_index=True)); st.success("Saved!"); st.rerun()
    st.dataframe(feed_df)

# --- 7. SALE ---
elif menu == "💰 Add Sale":
    st.title("💰 Add Sale")
    item = st.text_input("Item")
    amt = st.number_input("Amount KES", min_value=0)
    if st.button("Save Sale"):
        new = pd.DataFrame([{"Item": item, "Amount KES": amt, "Date": datetime.now()}])
        save("Sales", pd.concat([sales_df, new], ignore_index=True)); st.success("Saved!"); st.rerun()
    st.dataframe(sales_df)

# --- 8. EXPENSE ---
elif menu == "💸 Add Expense":
    st.title("💸 Add Expense")
    item = st.text_input("Expense Item e.g. Medicine, Labour")
    amt = st.number_input("Amount KES", min_value=0)
    if st.button("Save Expense"):
        new = pd.DataFrame([{"Item": item, "Amount KES": amt, "Date": datetime.now()}])
        save("Expenses", pd.concat([expenses_df, new], ignore_index=True)); st.success("Saved!"); st.rerun()
    st.dataframe(expenses_df)

# --- 9. INCOME ---
elif menu == "💰 Add Income":
    st.title("💰 Add Income")
    item = st.text_input("Income Item e.g. Eggs Sale, Milk Sale")
    amt = st.number_input("Amount KES", min_value=0)
    if st.button("Save Income"):
        new = pd.DataFrame([{"Item": item, "Amount KES": amt, "Date": datetime.now()}])
        save("Income", pd.concat([income_df, new], ignore_index=True)); st.success("Saved!"); st.rerun()
    st.dataframe(income_df)

# --- 10. VACCINATION ---
elif menu == "💉 Add Vaccination":
    st.title("💉 Add Vaccination")
    animal = st.text_input("Animal / Group e.g. Layers, Cow 1")
    vaccine = st.text_input("Vaccine Name e.g. Newcastle, FMD")
    last = st.date_input("Last Vaccinated Date", value=date.today())
    nxt = st.date_input("Next Vaccination Date", value=date.today())
    notes = st.text_input("Notes")
    if st.button("Save Vaccination"):
        new = pd.DataFrame([{"Animal": animal, "Vaccine": vaccine, "Last Date": str(last), "Next Date": str(nxt), "Notes": notes}])
        save("Vaccinations", pd.concat([vacc_df, new], ignore_index=True)); st.success("Saved!"); st.rerun()
    st.subheader("All Vaccinations"); st.dataframe(vacc_df)

# --- 11. REPORT ---
elif menu == "📊 Report / Profit":
    st.title("📊 Report / Profit")
    st.metric("Total Income (Sales + Income)", f"{total_income_all:,.0f} KES")
    st.metric("Total Expenses (Feed + Expenses)", f"{total_expense_all:,.0f} KES")
    st.metric("Profit", f"{profit_all:,.0f} KES")
    st.write("Sales"); st.dataframe(sales_df)
    st.write("Income"); st.dataframe(income_df)
    st.write("Feed"); st.dataframe(feed_df)
    st.write("Expenses"); st.dataframe(expenses_df)
    if os.path.exists(FILE):
        with open(FILE, "rb") as f:
            st.download_button("📥 Download Excel (Save to Excel)", f, file_name="farm_data.xlsx")

# --- 12. DAILY REPORT ---
elif menu == "📅 Daily Report":
    st.title("📅 Daily Report")
    st.write("Today:", str(date.today()))
    st.metric("Total Profit So Far", f"{profit_all:,.0f} KES")
    st.write("Eggs"); st.dataframe(eggs_df)
    st.write("Milk"); st.dataframe(milk_df)
    st.write("Feed"); st.dataframe(feed_df)
    st.write("Sales"); st.dataframe(sales_df)
    st.write("Income"); st.dataframe(income_df)
    st.write("Expenses"); st.dataframe(expenses_df)
    st.write("Livestock"); st.dataframe(livestock_df)
    st.write("Crops"); st.dataframe(crops_df)
    st.write("Vaccinations"); st.dataframe(vacc_df)

# --- 13. VIEW ALL ---
elif menu == "📁 View All Data":
    st.title("📁 View All Data - Save to Excel")
    for name, df in [("Livestock", livestock_df), ("Crops", crops_df), ("Eggs", eggs_df), ("Milk", milk_df), ("Feed", feed_df), ("Sales", sales_df), ("Expenses", expenses_df), ("Income", income_df), ("Vaccinations", vacc_df)]:
        st.subheader(name); st.dataframe(df)
    if os.path.exists(FILE):
        with open(FILE, "rb") as f:
            st.download_button("📥 Download Excel", f, file_name="farm_data.xlsx")
