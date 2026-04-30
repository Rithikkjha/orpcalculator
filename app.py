import streamlit as st
import pandas as pd
import numpy as np

# ─── Page Config ───
st.set_page_config(page_title="ORP Calculator", page_icon="🏍️", layout="wide")
st.title("🏍️ On-Road Price (ORP) Calculator")

# ─── Load Data ───
@st.cache_data
def load_logic_data(path):
    df = pd.read_excel(path, sheet_name='Sheet1')
    df.columns = df.columns.str.strip()
    numeric_cols = [col for col in df.columns if 'Date' not in col and col not in
                    ['Zone', 'State / UT', 'Category', 'Conditional Operator', 'Unit of Measurement',
                     'Road Safety Tax Category', 'S.SecTaxNT/Cess Category', 'IsWithOutGST']]
    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors='coerce').fillna(0)
    df['State_Normalized'] = df['State / UT'].str.strip().str.lower()
    return df

@st.cache_data
def load_insurance_data(path):
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    return df

@st.cache_data
def load_accessories_data(path):
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    return df

# ─── File paths ───
LOGIC_FILE = 'orp_logic.xlsx'
INSURANCE_FILE = 'insurance_logic.csv'
ACCESSORIES_FILE = 'accessories.csv'

try:
    df_rules = load_logic_data(LOGIC_FILE)
    df_insurance = load_insurance_data(INSURANCE_FILE)
    df_accessories = load_accessories_data(ACCESSORIES_FILE)
    data_loaded = True
except Exception as e:
    st.error(f"Error loading data files: {e}")
    data_loaded = False

if not data_loaded:
    st.stop()

# ─── Helper: Get insurance premium from CSV data ───
def calculate_insurance(engine_capacity, ex_showroom_price, df_ins):
    """Calculate insurance using the insurance premium CSV logic."""
    # Find matching engine capacity bracket
    matched = df_ins[
        (df_ins['Category'] == 'EngineCapacity') &
        (df_ins['CategoryValue1'] < engine_capacity) &
        (engine_capacity <= df_ins['CategoryValue2'])
    ].copy()

    if matched.empty:
        return 0, {}

    # Sort by sequence number
    matched = matched.sort_values('SequenceNumber')

    details = {}
    idv = 0
    od_premium = 0
    od_after_discount = 0
    addon_zero_dep = 0
    tp_premium = 0
    cpa = 0
    gst_rate = 0

    for _, row in matched.iterrows():
        cat = str(row['AmountCategory']).strip()
        amount = row['Amount']
        is_pct = int(row['IsPercentage'])

        if cat == 'IDV':
            idv = (amount / 100) * ex_showroom_price if is_pct else amount
            details['IDV'] = round(idv, 2)
        elif cat == 'Basic OD Premium':
            od_premium = (amount / 100) * idv if is_pct else amount
            details['Basic OD Premium'] = round(od_premium, 2)
        elif cat == 'OD Premium After Discount':
            od_after_discount = (amount / 100) * od_premium if is_pct else amount
            details['OD Premium After Discount'] = round(od_after_discount, 2)
        elif cat == 'Add on (Zero Dep)':
            addon_zero_dep = (amount / 100) * od_premium if is_pct else amount
            details['Add on (Zero Dep)'] = round(addon_zero_dep, 2)
        elif cat == 'Basic TP Premium':
            tp_premium = amount
            details['Basic TP Premium'] = round(tp_premium, 2)
        elif cat == 'CPA':
            cpa = amount
            details['CPA'] = round(cpa, 2)
        elif cat == 'GST':
            gst_rate = amount / 100 if is_pct else amount

    # Final OD = OD Premium - Discount + Add-on
    final_od = od_premium - od_after_discount + addon_zero_dep
    subtotal = final_od + tp_premium + cpa
    gst_amount = subtotal * gst_rate
    total_insurance = subtotal + gst_amount

    details['Final OD Premium'] = round(final_od, 2)
    details['Sub-total (before GST)'] = round(subtotal, 2)
    details['GST (18%)'] = round(gst_amount, 2)
    details['Total Insurance'] = round(total_insurance, 2)

    return round(total_insurance, 2), details

# ─── Helper: Get accessories for a model+variant ───
def get_accessories(model, variant, df_acc):
    matched = df_acc[
        (df_acc['Model'].str.strip().str.lower() == model.strip().lower()) &
        (df_acc['Variant Name'].str.strip().str.lower() == variant.strip().lower())
    ]
    return matched

# ─── Sidebar: Inputs ───
st.sidebar.header("Vehicle Details")

# State selection
states = sorted(df_rules['State / UT'].str.strip().unique())
selected_state = st.sidebar.selectbox("State", states)

# Model + Variant selection from accessories data
models = sorted(df_accessories['Model'].str.strip().unique())
selected_model = st.sidebar.selectbox("Model", models)

variants_for_model = sorted(
    df_accessories[df_accessories['Model'].str.strip() == selected_model]['Variant Name'].str.strip().unique()
)
selected_variant = st.sidebar.selectbox("Variant", variants_for_model if variants_for_model else ["N/A"])

ex_showroom_price = st.sidebar.number_input("Ex-Showroom Price (₹)", min_value=0, value=79500, step=500)
engine_capacity = st.sidebar.number_input("Engine Capacity (CC)", min_value=0.0, value=124.76, step=0.01, format="%.2f")

# Only show weight input if the selected state has weight-based rules
state_categories = df_rules[df_rules['State / UT'].str.strip() == selected_state]['Category'].str.strip().unique()
state_needs_weight = 'Weight' in state_categories

if state_needs_weight:
    vehicle_weight = st.sidebar.number_input("Vehicle Weight (KG) ⚠️ Required for this state", min_value=0.0, value=109.0, step=0.5, format="%.1f")
else:
    vehicle_weight = 0.0

calculate_btn = st.sidebar.button("🔢 Calculate ORP", type="primary", use_container_width=True)

# ─── Main Calculation ───
if calculate_btn:
    state_normalized = selected_state.strip().lower()
    state_rules = df_rules[df_rules['State_Normalized'] == state_normalized].copy()

    if state_rules.empty:
        st.error(f"No rules found for state: {selected_state}")
        st.stop()

    # ─── Find matching rule ───
    matched_rule = None
    for _, rule in state_rules.iterrows():
        category = str(rule.get('Category', '')).strip()
        op = str(rule.get('Conditional Operator', '')).strip().replace(" ", "")
        val1 = rule.get('Category Value1')
        val2 = rule.get('Category Value2')
        unit = str(rule.get('Unit of Measurement', '')).strip()
        is_without_gst = str(rule.get('IsWithOutGST', 'no')).strip().lower()
        gst_rate = rule.get('GST', 0)

        adj_price = ex_showroom_price
        if is_without_gst == 'yes' and gst_rate > 0:
            adj_price = ex_showroom_price / (1 + gst_rate)

        check_value = adj_price
        if category == 'Price' and unit == 'Lakh':
            check_value /= 100000
        elif category == 'Engine Capacity':
            check_value = engine_capacity
        elif category == 'Weight':
            check_value = vehicle_weight
        elif category != 'Price':
            continue

        rule_applies = False
        try:
            v1 = pd.to_numeric(val1, errors='coerce')
            v2 = pd.to_numeric(val2, errors='coerce')
            if op == '>,<=': rule_applies = v1 < check_value <= v2
            elif op == '>=,<': rule_applies = v1 <= check_value < v2
            elif op == '>=,<=': rule_applies = v1 <= check_value <= v2
            elif op == '>,<': rule_applies = v1 < check_value < v2
            elif op.lower() == 'lessthanequalto': rule_applies = check_value <= v1
            elif op.lower() == 'greaterthan': rule_applies = check_value > v1
            elif op.lower() == 'lessthan': rule_applies = check_value < v1
            elif op.lower() == 'greaterthanequalto': rule_applies = check_value >= v1
        except (TypeError, ValueError):
            continue

        if rule_applies:
            matched_rule = rule
            break

    if matched_rule is None:
        st.error(f"No matching rule found for {selected_state} with the given vehicle details.")
        st.stop()

    # ─── Calculate components ───
    rule = matched_rule
    is_without_gst = str(rule.get('IsWithOutGST', 'no')).strip().lower()
    gst_rate = rule.get('GST', 0)
    adj_price = ex_showroom_price
    if is_without_gst == 'yes' and gst_rate > 0:
        adj_price = ex_showroom_price / (1 + gst_rate)

    # Road Tax
    road_tax_val = rule['Road Tax']
    road_tax = road_tax_val * adj_price if road_tax_val < 1 else road_tax_val

    # Road Safety Tax
    rst_category = str(rule.get('Road Safety Tax Category', '')).strip()
    rst_value = rule.get('Road Safety Tax', 0)
    if rst_category == 'Vehicle Price':
        road_safety_tax = rst_value * adj_price
    elif rst_category == 'Registration Fees':
        road_safety_tax = rst_value * rule.get('Registration Fees', 0)
    elif rst_category == 'Road Tax':
        road_safety_tax = rst_value * road_tax
    else:
        road_safety_tax = rst_value

    # Insurance from CSV
    insurance_total, insurance_details = calculate_insurance(engine_capacity, ex_showroom_price, df_insurance)

    # Accessories
    acc_df = get_accessories(selected_model, selected_variant, df_accessories)
    accessory_total = acc_df['EX Showroom Price'].sum() if not acc_df.empty else 0

    # All components
    components = {
        'Road Tax': round(road_tax, 2),
        'Registration Fees': round(rule['Registration Fees'], 2),
        'Road Safety Tax': round(road_safety_tax, 2),
        'Service Charge': round(rule['Service Charge'], 2),
        'Green Tax': round(rule['Green Tax'], 2),
        'Temp Registration Charges': round(rule['Temporary Registration Charges'], 2),
        'HSRP Charges': round(rule['HSRP Charges'], 2),
        'Smart Card Fees': round(rule['Smart Card Fees'], 2),
        'Delivery Charges': round(rule['Delivery Charges'], 2),
        'State Development Charges': round(rule['State Development Charges'], 2),
        'Social Security Contribution': round(rule['Social Security Contribution'], 2),
        'Hypothication Fees': round(rule['Hypothication Fees'], 2),
        'Trade Certificate / Trade Tax': round(rule['Trade Certificate Fees / Trade Tax'], 2),
        'Inspection Fees': round(rule['Inspection Fees'], 2),
        'Agent Fees': round(rule['Agent Fees'], 2),
        'S.SecTaxNT/Cess': round(rule['S.SecTaxNT/Cess'], 2),
        'Society Fees': round(rule['Society Fees'], 2),
        'Scanning Fee': round(rule['Scanning Fee'], 2),
        'Postal Fees': round(rule['Postal Fees'], 2),
        'RTO Booklet': round(rule['RTO Booklet'], 2),
        'DTO Transport Certificate': round(rule['DTO Transport Certificate'], 2),
        'Document Charges': round(rule['Document Charges'], 2),
        'Other 2': round(rule['Other 2'], 2),
        'Other 3': round(rule['Other 3'], 2),
        'TCS': round(rule['TCS'], 2),
        'Handling Charges': round(rule['Handling Charges'], 2),
        'Insurance': insurance_total,
        'Accessories': round(accessory_total, 2),
    }

    total_components = sum(components.values())
    total_orp = round(ex_showroom_price + total_components, 2)

    # ─── Display Results ───
    st.divider()

    col1, col2, col3 = st.columns(3)
    col1.metric("Ex-Showroom Price", f"₹{ex_showroom_price:,.2f}")
    col2.metric("Total Add-ons", f"₹{total_components:,.2f}")
    col3.metric("🏷️ Total ORP", f"₹{total_orp:,.0f}")

    st.divider()

    # Two-column layout for details
    left_col, right_col = st.columns(2)

    with left_col:
        st.subheader("📋 Component Breakdown")
        # Filter out zero components for cleaner display
        non_zero = {k: v for k, v in components.items() if v != 0}
        breakdown_df = pd.DataFrame(
            [(k, f"₹{v:,.2f}") for k, v in non_zero.items()],
            columns=['Component', 'Amount']
        )
        st.dataframe(breakdown_df, use_container_width=True, hide_index=True)

    with right_col:
        st.subheader("🛡️ Insurance Breakdown")
        if insurance_details:
            ins_df = pd.DataFrame(
                [(k, f"₹{v:,.2f}") for k, v in insurance_details.items()],
                columns=['Component', 'Amount']
            )
            st.dataframe(ins_df, use_container_width=True, hide_index=True)
        else:
            st.warning("No insurance bracket matched for this engine capacity.")

        st.subheader("🔧 Accessories")
        if not acc_df.empty:
            acc_display = acc_df[['PRODUCT NAME', 'Part No', 'EX Showroom Price']].copy()
            acc_display.columns = ['Product', 'Part No', 'Price (₹)']
            st.dataframe(acc_display, use_container_width=True, hide_index=True)
            st.write(f"**Total Accessories: ₹{accessory_total:,.2f}**")
        else:
            st.info("No accessories found for this model/variant.")

    # Rule info
    with st.expander("ℹ️ Rule Details"):
        st.write(f"**State:** {selected_state}")
        st.write(f"**Category:** {rule.get('Category')} | **Operator:** {rule.get('Conditional Operator')} | **Values:** {rule.get('Category Value1')} - {rule.get('Category Value2')}")
        st.write(f"**IsWithOutGST:** {rule.get('IsWithOutGST')} | **GST Rate:** {gst_rate}")
        if is_without_gst == 'yes':
            st.write(f"**GST-Adjusted Price:** ₹{adj_price:,.2f}")
        st.write(f"**Road Tax Rate:** {road_tax_val} ({'percentage' if road_tax_val < 1 else 'flat'})")
