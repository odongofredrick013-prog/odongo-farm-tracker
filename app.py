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

# --- LOAD DATA ---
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

eggs_df = load("Eggs")
milk_df = load("Milk")
feed_df = load("Feed")
sales_df = load("Sales")
vacc_df = load("Vaccinations")

st.sidebar.title("🐔 ODONGO'S FARM")
st.sidebar.write("Welcome, Boss!")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

menu = st.sidebar.radio("Navigation", ["🏠 Home / Dashboard", "🥚 Add Eggs", "🥛 Add Milk", "🌾 Add Feed Cost", "💰 Add Sale", "💉 Add Vaccination", "📊 View My Excel Data"])

# --- DASHBOARD ---
if menu == "🏠 Home / Dashboard":
    st.title("🏠 Dashboard")
    total_sales = sales_df["Amount KES"].sum() if "Amount KES" in sales_df.columns and len(sales_df)>0 else 0
    total_feed = feed_df["Cost KES"].sum() if "Cost KES" in feed_df.columns and len(feed_df)>0 else 0
    profit = total_sales - total_feed
    total_eggs = eggs_df["Eggs"].sum() if "Eggs" in eggs_df.columns and len(eggs_df)>0 else 0
    total_milk = milk_df["Litres"].sum() if "Litres" in milk_df.columns and len(milk_df)>0 else 0

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Sales", f"{total_sales:,.0f} KES")
    c2.metric("Total Feed Cost", f"{total_feed:,.0f} KES")
    c3.metric("PROFIT / LOSS", f"{profit:,.0f} KES", delta=f"{profit:,.0f}")
    c4.metric("Eggs / Milk", f"{total_eggs:.0f} eggs / {total_milk:.0f} L")

    # --- PROFIT GRAPH ---
    st.subheader("📈 Profit & Loss - Sales vs Feed Cost")
    if len(sales_df)>0 or len(feed_df)>0:
        # Make daily summary
        s = sales_df.copy(); f = feed_df.copy()
        if len(s)>0:
            s["Date"] = pd.to_datetime(s["Date"]).dt.date
            s = s.groupby("Date")["Amount KES"].sum().reset_index().rename(columns={"Amount KES":"Sales"})
        if len(f)>0:
            f["Date"] = pd.to_datetime(f["Date"]).dt.date
            f = f.groupby("Date")["Cost KES"].sum().reset_index().rename(columns={"Cost KES":"Feed Cost"})
        if len(s)>0 and len(f)>0:
            merged = pd.merge(s,f,on="Date",how="outer").fillna(0)
        elif len(s)>0:
            merged = s; merged["Feed Cost"]=0
        else:
            merged = f; merged["Sales"]=0
        merged["Profit"] = merged["Sales"] - merged["Feed Cost"]
        merged = merged.sort_values("Date")
        st.bar_chart(merged.set_index("Date")[["Sales","Feed Cost"]])
        st.line_chart(merged.set_index("Date")[["Profit"]])
        st.write("Green line up = Profit, Down below 0 = Loss")
        st.dataframe(merged)
    else:
        st.info("No sales/feed data yet")

    # --- EGGS & MILK GRAPH ---
    st.subheader("🥚🥛 Eggs & Milk Production")
    if len(eggs_df)>0:
        e = eggs_df.copy(); e["Date"]=pd.to_datetime(e["Date"]).dt.date
        st.bar_chart(e.groupby("Date")["Eggs"].sum())
    if len(milk_df)>0:
        m = milk_df.copy(); m["Date"]=pd.to_datetime(m["Date"]).dt.date
        st.bar_chart(m.groupby("Date")["Litres"].sum())

    # --- VACCINATION DAYS ---
    st.subheader("💉 Vaccination Days")
    if len(vacc_df)>0 and "Next Date" in vacc_df.columns:
        vacc_df["Next Date"] = pd.to_datetime(vacc_df["Next Date"]).dt.date
        today = date.today()
        vacc_df["Days Left"] = (vacc_df["Next Date"] - today).apply(lambda x: x.days)
        st.dataframe(vacc_df)
        overdue = vacc_df[vacc_df["Days Left"]<0]
        soon = vacc_df[(vacc_df["Days Left"]>=0) & (vacc_df["Days Left"]<=7)]
        if len(overdue)>0:
            st.error(f"⚠️ OVERDUE: {len(overdue)} vaccinations missed!")
        if len(soon)>0:
            st.warning(f"⏰ DUE SOON (7 days): {len(soon)} vaccinations")
            for _,r in soon.iterrows():
                st.write(f"• {r.get('Animal','')} - {r.get('Vaccine','')} in {r['Days Left']} days ({r['Next Date']})")
        if len(overdue)==0 and len(soon)==0:
            st.success("✅ No vaccinations due in next 7 days")
    else:
        st.info("No vaccinations added yet. Go to Add Vaccination.")

    st.subheader("Eggs"); st.dataframe(eggs_df)
    st.subheader("Milk"); st.dataframe(milk_df)
    st.subheader("Feed"); st.dataframe(feed_df)
    st.subheader("Sales"); st.dataframe(sales_df)

# --- ADD FORMS ---
elif menu == "🥚 Add Eggs":
    st.title("Add Eggs")
    n = st.number_input("Eggs", min_value=0)
    if st.button("Save Eggs"):
        new = pd.DataFrame([{"Eggs":n, "Date":datetime.now()}])
        save("Eggs", pd.concat([eggs_df,new], ignore_index=True)); st.success("Saved!"); st.rerun()

elif menu == "🥛 Add Milk":
    st.title("Add Milk")
    n = st.number_input("Litres", min_value=0)
    if st.button("Save Milk"):
        new = pd.DataFrame([{"Litres":n, "Date":datetime.now()}])
        save("Milk", pd.concat([milk_df,new], ignore_index=True)); st.success("Saved!"); st.rerun()

elif menu == "🌾 Add Feed Cost":
    st.title("Add Feed Cost")
    item = st.text_input("Item")
    cost = st.number_input("Cost KES", min_value=0)
    if st.button("Save Feed"):
        new = pd.DataFrame([{"Item":item, "Cost KES":cost, "Date":datetime.now()}])
        save("Feed", pd.concat([feed_df,new], ignore_index=True)); st.success("Saved!"); st.rerun()

elif menu == "💰 Add Sale":
    st.title("Add Sale")
    item = st.text_input("Item")
    amt = st.number_input("Amount KES", min_value=0)
    if st.button("Save Sale"):
        new = pd.DataFrame([{"Item":item, "Amount KES":amt, "Date":datetime.now()}])
        save("Sales", pd.concat([sales_df,new], ignore_index=True)); st.success("Saved!"); st.rerun()

elif menu == "💉 Add Vaccination":
    st.title("💉 Add Vaccination")
    animal = st.text_input("Animal / Group e.g. Layers, Cow 1")
    vaccine = st.text_input("Vaccine Name e.g. Newcastle, FMD")
    last = st.date_input("Last Vaccinated Date", value=date.today())
    nxt = st.date_input("Next Vaccination Date", value=date.today())
    notes = st.text_input("Notes")
    if st.button("Save Vaccination"):
        new = pd.DataFrame([{"Animal":animal, "Vaccine":vaccine, "Last Date":str(last), "Next Date":str(nxt), "Notes":notes}])
        save("Vaccinations", pd.concat([vacc_df,new], ignore_index=True)); st.success("Saved!"); st.rerun()

elif menu == "📊 View My Excel Data":
    st.title("View My Excel Data")
    st.write("Eggs"); st.dataframe(eggs_df)
    st.write("Milk"); st.dataframe(milk_df)
    st.write("Feed"); st.dataframe(feed_df)
    st.write("Sales"); st.dataframe(sales_df)
    st.write("Vaccinations"); st.dataframe(vacc_df)
