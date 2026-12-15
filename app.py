import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta

st.set_page_config(
    page_title="SmartWatt | Energy Dashboard",
    page_icon=" ",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------- THEME & STYLING -------------------------
st.markdown("""
<style>
    .stApp { background: #f5f8f6; }
    [data-testid="stSidebar"] { background: #103b2b; }
    [data-testid="stSidebar"] * { color: #f4fff8 !important; }
    .brand { font-size: 27px; font-weight: 800; color: #ffffff; padding: 8px 0 2px 0; }
    .brand-sub { color: #b8d8c7; font-size: 12px; margin-bottom: 22px; }
    .page-kicker { color: #16834b; font-weight: 700; letter-spacing: 1.4px; font-size: 11px; }
    .page-title { color: #153b2c; font-size: 32px; font-weight: 800; margin: 0 0 4px 0; }
    .page-desc { color: #718078; font-size: 14px; margin-bottom: 20px; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e5eee8; padding: 17px 18px;
        border-radius: 13px; box-shadow: 0 2px 8px rgba(16,59,43,.035);
    }
    div[data-testid="stMetricLabel"] { color: #718078; }
    div[data-testid="stMetricValue"] { color: #153b2c; font-weight: 750; }
    div.stButton > button[kind="primary"] {
        background: #16834b; border: 0; border-radius: 9px; font-weight: 650;
    }
    div.stButton > button[kind="primary"]:hover { background: #10683b; }
    .note {
        background: #eaf5ee; border-left: 4px solid #16834b; padding: 12px 15px;
        border-radius: 7px; color: #28533c; font-size: 13px;
    }
    .small-muted { color: #77857d; font-size: 12px; }
    h1, h2, h3 { color: #153b2c; }
</style>
""", unsafe_allow_html=True)

# ------------------------- SAMPLE DATA -------------------------
def make_sample_usage():
    today = date.today()
    values = [7.2, 8.1, 6.8, 9.3, 8.7, 7.9, 8.4, 9.0, 7.5, 8.2,
              9.4, 8.8, 7.7, 8.5, 9.1, 8.0, 7.4, 8.6, 9.2, 8.3,
              7.8, 8.9, 9.5, 8.1, 7.6, 8.7, 9.0, 8.4, 7.9, 8.2]
    return pd.DataFrame({
        "Date": [today - timedelta(days=29-i) for i in range(30)],
        "Units (kWh)": values
    })

if "usage_df" not in st.session_state:
    st.session_state.usage_df = make_sample_usage()
if "appliances" not in st.session_state:
    st.session_state.appliances = [
        {"Appliance": "Air Conditioner", "Power (W)": 1500, "Hours/day": 5, "Quantity": 1},
        {"Appliance": "Refrigerator", "Power (W)": 250, "Hours/day": 10, "Quantity": 1},
        {"Appliance": "Ceiling Fan", "Power (W)": 75, "Hours/day": 8, "Quantity": 3},
        {"Appliance": "LED Bulb", "Power (W)": 12, "Hours/day": 6, "Quantity": 5},
    ]
if "bill_history" not in st.session_state:
    st.session_state.bill_history = []

# ------------------------- CALCULATIONS -------------------------
def energy_charge(units):
    """Illustrative progressive slab tariff; replace with local DISCOM rates."""
    remaining = max(float(units), 0)
    charge = 0.0
    slabs = [(100, 3.0), (100, 5.0), (100, 7.0)]
    for limit, rate in slabs:
        used = min(remaining, limit)
        charge += used * rate
        remaining -= used
        if remaining <= 0:
            break
    if remaining > 0:
        charge += remaining * 8.0
    return charge

def calculate_bill(units, fixed_charge=75.0, tax_percent=5.0):
    energy = energy_charge(units)
    subtotal = energy + fixed_charge
    tax = subtotal * tax_percent / 100
    return {
        "Energy charge": energy,
        "Fixed charge": fixed_charge,
        "Tax": tax,
        "Total": subtotal + tax
    }

def appliance_units(power, hours, quantity, days=30):
    return power * hours * quantity * days / 1000

def money(value):
    return f"₹{value:,.2f}"

# ------------------------- SIDEBAR -------------------------
with st.sidebar:
    st.markdown('<div class="brand"> SmartWatt</div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-sub">SMART ENERGY MANAGEMENT</div>', unsafe_allow_html=True)
    page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Bill Calculator", "Energy Monitoring",
         "Appliance Monitoring", "Bill History", "Energy Saving Tips"],
        label_visibility="visible"
    )
    st.divider()
    st.caption("YOUR ENERGY, UNDER CONTROL")
    st.caption("● Demo mode · Sample data")
    st.caption("Version 1.0")

# ------------------------- PAGE HELPERS -------------------------
def heading(kicker, title, desc):
    st.markdown(f'<div class="page-kicker">{kicker}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-desc">{desc}</div>', unsafe_allow_html=True)

def chart_layout(fig):
    fig.update_layout(
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(color="#52645a"),
        margin=dict(l=15, r=15, t=35, b=15),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="#edf2ee"),
        legend_title_text=""
    )
    return fig

usage = st.session_state.usage_df.copy()
monthly_units = float(usage["Units (kWh)"].sum())
daily_avg = monthly_units / max(len(usage), 1)
estimated = calculate_bill(monthly_units)["Total"]

# ------------------------- DASHBOARD -------------------------
if page == "Dashboard":
    heading("OVERVIEW", "Energy Dashboard", "Monitor your electricity usage and understand your estimated energy costs.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Monthly consumption", f"{monthly_units:.1f} kWh", "Last 30 days")
    c2.metric("Estimated bill", money(estimated), "Illustrative tariff")
    c3.metric("Daily average", f"{daily_avg:.2f} kWh")
    c4.metric("Appliances tracked", str(len(st.session_state.appliances)))
    st.write("")
    left, right = st.columns([1.65, 1])
    with left:
        st.subheader("Electricity consumption")
        fig = px.area(usage, x="Date", y="Units (kWh)", markers=True)
        fig.update_traces(line_color="#16834b", fillcolor="rgba(22,131,75,.13)")
        st.plotly_chart(chart_layout(fig), use_container_width=True)
    with right:
        st.subheader("Consumption snapshot")
        avg = usage["Units (kWh)"].mean()
        highest = usage.loc[usage["Units (kWh)"].idxmax()]
        lowest = usage.loc[usage["Units (kWh)"].idxmin()]
        st.metric("Average daily usage", f"{avg:.2f} kWh")
        st.metric("Highest usage day", f"{highest['Units (kWh)']:.1f} kWh",
                  highest["Date"].strftime("%d %b"))
        st.metric("Lowest usage day", f"{lowest['Units (kWh)']:.1f} kWh",
                  lowest["Date"].strftime("%d %b"))
    st.subheader("Quick actions")
    q1, q2, q3 = st.columns(3)
    with q1:
        if st.button("🧮 Calculate a bill", use_container_width=True):
            st.session_state.quick_page = "Bill Calculator"
            st.rerun()
    with q2:
        if st.button("📊 View energy trends", use_container_width=True):
            st.session_state.quick_page = "Energy Monitoring"
            st.rerun()
    with q3:
        if st.button("🔌 Manage appliances", use_container_width=True):
            st.session_state.quick_page = "Appliance Monitoring"
            st.rerun()
    st.markdown('<div class="note">Tip: Enter your actual meter readings in Energy Monitoring to replace the sample data.</div>', unsafe_allow_html=True)

# ------------------------- BILL CALCULATOR -------------------------
elif page == "Bill Calculator":
    heading("BILL ESTIMATION", "Electricity Bill Calculator", "Estimate your electricity charges using a progressive unit-based tariff.")
    left, right = st.columns([1.05, 1])
    with left:
        st.subheader("Enter billing details")
        units = st.number_input("Electricity consumed (units / kWh)", min_value=0.0, value=250.0, step=1.0)
        fixed = st.number_input("Fixed charge (₹)", min_value=0.0, value=75.0, step=5.0)
        tax = st.number_input("Additional tax (%)", min_value=0.0, max_value=100.0, value=5.0, step=0.5)
        bill_date = st.date_input("Billing date", value=date.today())
        calculate = st.button("Calculate electricity bill", type="primary", use_container_width=True)
    result = calculate_bill(units, fixed, tax)
    with right:
        st.subheader("Estimated bill summary")
        st.metric("Total estimated amount", money(result["Total"]))
        summary = pd.DataFrame({
            "Description": ["Energy charge", "Fixed charge", "Tax", "Total"],
            "Amount (₹)": [result["Energy charge"], result["Fixed charge"], result["Tax"], result["Total"]]
        })
        st.dataframe(summary, hide_index=True, use_container_width=True)
        st.caption("Tariff slabs used: first 100 units ₹3, next 100 ₹5, next 100 ₹7, remaining units ₹8.")
    if calculate:
        record = {"Date": bill_date, "Units (kWh)": units, "Energy charge": result["Energy charge"],
                  "Fixed charge": fixed, "Tax": result["Tax"], "Total (₹)": result["Total"]}
        st.session_state.bill_history.insert(0, record)
        st.success(f"Bill calculated and saved to history: {money(result['Total'])}")
    st.markdown('<div class="note">Note: These are sample educational tariff rates, not an official electricity-provider tariff. Actual bills may include subsidies, fuel adjustments, duties and other charges.</div>', unsafe_allow_html=True)

# ------------------------- ENERGY MONITORING -------------------------
elif page == "Energy Monitoring":
    heading("USAGE ANALYTICS", "Energy Monitoring", "Explore daily consumption and enter your own meter readings.")
    tab1, tab2 = st.tabs(["Consumption trends", "Add meter reading"])
    with tab1:
        period = st.selectbox("View period", ["Last 7 days", "Last 30 days", "All available data"])
        if period == "Last 7 days":
            view = usage.tail(7)
        else:
            view = usage
        total = view["Units (kWh)"].sum()
        a, b, c = st.columns(3)
        a.metric("Total units", f"{total:.1f} kWh")
        b.metric("Daily average", f"{view['Units (kWh)'].mean():.2f} kWh")
        c.metric("Peak daily usage", f"{view['Units (kWh)'].max():.1f} kWh")
        fig = px.line(view, x="Date", y="Units (kWh)", markers=True)
        fig.update_traces(line_color="#16834b", line_width=3, marker_size=7)
        st.plotly_chart(chart_layout(fig), use_container_width=True)
        st.dataframe(view.sort_values("Date", ascending=False), hide_index=True, use_container_width=True)
    with tab2:
        with st.form("meter_form"):
            reading_date = st.date_input("Reading date", value=date.today())
            reading_units = st.number_input("Daily consumption (kWh)", min_value=0.0, value=8.0, step=0.1)
            submitted = st.form_submit_button("Save meter reading", type="primary")
        if submitted:
            new_row = pd.DataFrame([{"Date": reading_date, "Units (kWh)": reading_units}])
            st.session_state.usage_df = pd.concat([st.session_state.usage_df, new_row], ignore_index=True)
            st.success("Meter reading added successfully.")
            st.rerun()

# ------------------------- APPLIANCE MONITORING -------------------------
elif page == "Appliance Monitoring":
    heading("DEVICE ANALYSIS", "Appliance Monitoring", "Estimate how much electricity each appliance uses.")
    with st.expander("Add a new appliance", expanded=True):
        with st.form("appliance_form"):
            name = st.text_input("Appliance name", placeholder="e.g. Washing Machine")
            x1, x2, x3 = st.columns(3)
            power = x1.number_input("Power rating (Watts)", min_value=1, value=500, step=10)
            hours = x2.number_input("Hours used per day", min_value=0.0, max_value=24.0, value=2.0, step=0.5)
            quantity = x3.number_input("Quantity", min_value=1, value=1, step=1)
            add = st.form_submit_button("Add appliance", type="primary")
        if add:
            if name.strip():
                st.session_state.appliances.append({"Appliance": name.strip(), "Power (W)": power,
                                                    "Hours/day": hours, "Quantity": quantity})
                st.success(f"{name} added.")
                st.rerun()
            else:
                st.error("Please enter an appliance name.")
    appliance_df = pd.DataFrame(st.session_state.appliances)
    if not appliance_df.empty:
        appliance_df["Monthly units (kWh)"] = appliance_df.apply(
            lambda r: appliance_units(r["Power (W)"], r["Hours/day"], r["Quantity"]), axis=1)
        appliance_df["Estimated monthly cost (₹)"] = appliance_df["Monthly units (kWh)"] * 5
        total_units = appliance_df["Monthly units (kWh)"].sum()
        m1, m2 = st.columns(2)
        m1.metric("Estimated monthly appliance usage", f"{total_units:.1f} kWh")
        m2.metric("Approximate cost at ₹5/unit", money(total_units * 5))
        st.subheader("Appliance breakdown")
        st.dataframe(appliance_df, hide_index=True, use_container_width=True)
        fig = px.bar(appliance_df, x="Appliance", y="Monthly units (kWh)", color="Appliance")
        st.plotly_chart(chart_layout(fig), use_container_width=True)
        remove_name = st.selectbox("Select an appliance to remove", ["— Select —"] + appliance_df["Appliance"].tolist())
        if st.button("Remove selected appliance"):
            if remove_name != "— Select —":
                st.session_state.appliances = [a for a in st.session_state.appliances if a["Appliance"] != remove_name]
                st.rerun()
    st.caption("Formula: (Power in watts × hours per day × quantity × 30) ÷ 1000.")

# ------------------------- BILL HISTORY -------------------------
elif page == "Bill History":
    heading("RECORDS", "Bill History", "Review bills calculated during this session.")
    history = st.session_state.bill_history
    if history:
        df = pd.DataFrame(history)
        st.metric("Saved bill calculations", len(df))
        st.dataframe(df, hide_index=True, use_container_width=True)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download bill history (CSV)", csv, "smartwatt_bill_history.csv", "text/csv")
        if st.button("Clear bill history"):
            st.session_state.bill_history = []
            st.rerun()
    else:
        st.info("No bills have been saved yet. Visit Bill Calculator and calculate a bill to see it here.")

# ------------------------- ENERGY SAVING TIPS -------------------------
elif page == "Energy Saving Tips":
    heading("USE ENERGY WISELY", "Energy Saving Tips", "Simple ways to reduce electricity consumption and manage costs.")
    tips = [
        ("❄️", "Use air conditioning efficiently", "Set the temperature around 24–26°C where comfortable, clean filters regularly and keep doors closed."),
        ("💡", "Switch to LED lighting", "Replace traditional bulbs with LED bulbs and switch off lights when rooms are not in use."),
        ("🔌", "Avoid standby power", "Unplug chargers and switch off devices that are not being used."),
        ("🧺", "Use appliances efficiently", "Run washing machines with full loads and choose energy-efficient settings."),
        ("☀️", "Make use of daylight", "Use natural light during the day and consider suitable energy-efficient solutions."),
        ("📊", "Track your consumption", "Check your meter readings regularly and compare usage across weeks and months.")
    ]
    for icon, title, description in tips:
        with st.container(border=True):
            st.markdown(f"### {icon} {title}")
            st.write(description)
    st.markdown('<div class="note">Smart habit: Monitor your electricity usage every week. Small changes in daily habits can add up over time.</div>', unsafe_allow_html=True)

st.divider()
st.markdown('<p class="small-muted">SmartWatt · Academic demonstration project · Sample data and illustrative tariffs</p>', unsafe_allow_html=True)
