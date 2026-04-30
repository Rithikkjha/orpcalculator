import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import numpy as np
import os
import sys

# ─── Resolve base path (works for both script and PyInstaller exe) ───
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOGIC_FILE = os.path.join(BASE_DIR, 'orp_logic.xlsx')
INSURANCE_FILE = os.path.join(BASE_DIR, 'insurance_logic.csv')
ACCESSORIES_FILE = os.path.join(BASE_DIR, 'accessories.csv')


# ─── Load Data ───
def load_data():
    errors = []
    df_rules, df_insurance, df_accessories = None, None, None

    if not os.path.exists(LOGIC_FILE):
        errors.append(f"Missing: orp_logic.xlsx")
    else:
        df_rules = pd.read_excel(LOGIC_FILE, sheet_name='Sheet1')
        df_rules.columns = df_rules.columns.str.strip()
        numeric_cols = [col for col in df_rules.columns if 'Date' not in col and col not in
                        ['Zone', 'State / UT', 'Category', 'Conditional Operator', 'Unit of Measurement',
                         'Road Safety Tax Category', 'S.SecTaxNT/Cess Category', 'IsWithOutGST']]
        df_rules[numeric_cols] = df_rules[numeric_cols].apply(pd.to_numeric, errors='coerce').fillna(0)
        df_rules['State_Normalized'] = df_rules['State / UT'].str.strip().str.lower()

    if not os.path.exists(INSURANCE_FILE):
        errors.append(f"Missing: insurance_logic.csv")
    else:
        df_insurance = pd.read_csv(INSURANCE_FILE)
        df_insurance.columns = df_insurance.columns.str.strip()

    if not os.path.exists(ACCESSORIES_FILE):
        errors.append(f"Missing: accessories.csv")
    else:
        df_accessories = pd.read_csv(ACCESSORIES_FILE)
        df_accessories.columns = df_accessories.columns.str.strip()

    return df_rules, df_insurance, df_accessories, errors


# ─── Insurance Calculation ───
def calculate_insurance(engine_capacity, ex_showroom_price, df_ins):
    matched = df_ins[
        (df_ins['Category'] == 'EngineCapacity') &
        (df_ins['CategoryValue1'] < engine_capacity) &
        (engine_capacity <= df_ins['CategoryValue2'])
    ].copy()

    if matched.empty:
        return 0, {}

    matched = matched.sort_values('SequenceNumber')
    details = {}
    idv = od_premium = od_after_discount = addon_zero_dep = tp_premium = cpa = gst_rate = 0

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

    final_od = od_premium - od_after_discount + addon_zero_dep
    subtotal = final_od + tp_premium + cpa
    gst_amount = subtotal * gst_rate
    total_insurance = subtotal + gst_amount

    details['Final OD Premium'] = round(final_od, 2)
    details['Sub-total (before GST)'] = round(subtotal, 2)
    details['GST (18%)'] = round(gst_amount, 2)
    details['Total Insurance'] = round(total_insurance, 2)

    return round(total_insurance, 2), details


# ─── Main App ───
class ORPCalculatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ORP Calculator")
        self.root.geometry("1100x750")
        self.root.minsize(900, 650)

        # Load data
        self.df_rules, self.df_insurance, self.df_accessories, errors = load_data()
        if errors:
            messagebox.showerror("Data Error", "\n".join(errors) +
                                 "\n\nPlace the data files in the same folder as this app.")
            sys.exit(1)

        self.setup_styles()
        self.build_ui()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'), foreground='#1a5276')
        style.configure('Header.TLabel', font=('Segoe UI', 11, 'bold'), foreground='#2c3e50')
        style.configure('Result.TLabel', font=('Segoe UI', 12, 'bold'), foreground='#27ae60')
        style.configure('Big.TLabel', font=('Segoe UI', 18, 'bold'), foreground='#e74c3c')
        style.configure('Calc.TButton', font=('Segoe UI', 11, 'bold'), padding=10)

    def build_ui(self):
        # ─── Title ───
        title_frame = ttk.Frame(self.root, padding=10)
        title_frame.pack(fill='x')
        ttk.Label(title_frame, text="🏍️ ORP Calculator", style='Title.TLabel').pack(side='left')

        # ─── Main container ───
        main = ttk.PanedWindow(self.root, orient='horizontal')
        main.pack(fill='both', expand=True, padx=10, pady=5)

        # ─── Left: Inputs ───
        left = ttk.LabelFrame(main, text="  Vehicle Details  ", padding=15)
        main.add(left, weight=1)

        # State
        ttk.Label(left, text="State:", style='Header.TLabel').pack(anchor='w', pady=(5, 2))
        self.state_var = tk.StringVar()
        states = sorted(self.df_rules['State / UT'].str.strip().unique())
        self.state_combo = ttk.Combobox(left, textvariable=self.state_var, values=states,
                                         state='readonly', width=35)
        self.state_combo.pack(anchor='w', pady=(0, 8))
        if states:
            self.state_combo.set(states[0])
        self.state_combo.bind('<<ComboboxSelected>>', self.on_state_change)

        # Model
        ttk.Label(left, text="Model:", style='Header.TLabel').pack(anchor='w', pady=(5, 2))
        self.model_var = tk.StringVar()
        models = sorted(self.df_accessories['Model'].str.strip().unique())
        self.model_combo = ttk.Combobox(left, textvariable=self.model_var, values=models,
                                         state='readonly', width=35)
        self.model_combo.pack(anchor='w', pady=(0, 8))
        self.model_combo.bind('<<ComboboxSelected>>', self.on_model_change)

        # Variant
        ttk.Label(left, text="Variant:", style='Header.TLabel').pack(anchor='w', pady=(5, 2))
        self.variant_var = tk.StringVar()
        self.variant_combo = ttk.Combobox(left, textvariable=self.variant_var, state='readonly', width=35)
        self.variant_combo.pack(anchor='w', pady=(0, 8))

        # Ex-Showroom Price
        ttk.Label(left, text="Ex-Showroom Price (₹):", style='Header.TLabel').pack(anchor='w', pady=(5, 2))
        self.price_var = tk.StringVar(value="79500")
        ttk.Entry(left, textvariable=self.price_var, width=37, font=('Segoe UI', 10)).pack(anchor='w', pady=(0, 8))

        # Engine Capacity
        ttk.Label(left, text="Engine Capacity (CC):", style='Header.TLabel').pack(anchor='w', pady=(5, 2))
        self.engine_var = tk.StringVar(value="124.76")
        ttk.Entry(left, textvariable=self.engine_var, width=37, font=('Segoe UI', 10)).pack(anchor='w', pady=(0, 8))

        # Vehicle Weight (only shown for weight-based states)
        self.weight_label = ttk.Label(left, text="Vehicle Weight (KG) ⚠️ Required:", style='Header.TLabel')
        self.weight_var = tk.StringVar(value="109.0")
        self.weight_entry = ttk.Entry(left, textvariable=self.weight_var, width=37, font=('Segoe UI', 10))
        # Hidden by default, shown when state needs weight
        self.weight_visible = False

        # Calculate button
        ttk.Button(left, text="🔢  Calculate ORP", style='Calc.TButton',
                   command=self.calculate).pack(anchor='w', pady=(15, 5), fill='x')

        # Total ORP display
        self.total_label = ttk.Label(left, text="", style='Big.TLabel')
        self.total_label.pack(anchor='w', pady=(10, 5))

        # ─── Right: Results ───
        right = ttk.Frame(main, padding=5)
        main.add(right, weight=2)

        # Notebook for tabs
        self.notebook = ttk.Notebook(right)
        self.notebook.pack(fill='both', expand=True)

        # Tab 1: Component Breakdown
        self.breakdown_frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.breakdown_frame, text="  📋 Breakdown  ")

        self.breakdown_tree = ttk.Treeview(self.breakdown_frame, columns=('Component', 'Amount'),
                                            show='headings', height=20)
        self.breakdown_tree.heading('Component', text='Component')
        self.breakdown_tree.heading('Amount', text='Amount (₹)')
        self.breakdown_tree.column('Component', width=250)
        self.breakdown_tree.column('Amount', width=150, anchor='e')
        scrollbar1 = ttk.Scrollbar(self.breakdown_frame, orient='vertical', command=self.breakdown_tree.yview)
        self.breakdown_tree.configure(yscrollcommand=scrollbar1.set)
        self.breakdown_tree.pack(side='left', fill='both', expand=True)
        scrollbar1.pack(side='right', fill='y')

        # Tab 2: Insurance Details
        self.insurance_frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.insurance_frame, text="  🛡️ Insurance  ")

        self.insurance_tree = ttk.Treeview(self.insurance_frame, columns=('Component', 'Amount'),
                                            show='headings', height=12)
        self.insurance_tree.heading('Component', text='Component')
        self.insurance_tree.heading('Amount', text='Amount (₹)')
        self.insurance_tree.column('Component', width=250)
        self.insurance_tree.column('Amount', width=150, anchor='e')
        self.insurance_tree.pack(fill='both', expand=True)

        # Tab 3: Accessories
        self.acc_frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.acc_frame, text="  🔧 Accessories  ")

        self.acc_tree = ttk.Treeview(self.acc_frame, columns=('Product', 'PartNo', 'Price'),
                                      show='headings', height=12)
        self.acc_tree.heading('Product', text='Product Name')
        self.acc_tree.heading('PartNo', text='Part No')
        self.acc_tree.heading('Price', text='Price (₹)')
        self.acc_tree.column('Product', width=250)
        self.acc_tree.column('PartNo', width=120)
        self.acc_tree.column('Price', width=100, anchor='e')
        self.acc_tree.pack(fill='both', expand=True)

        self.acc_total_label = ttk.Label(self.acc_frame, text="", style='Header.TLabel')
        self.acc_total_label.pack(anchor='e', pady=(5, 0))

        # Tab 4: Rule Details
        self.rule_frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.rule_frame, text="  ℹ️ Rule Details  ")

        self.rule_tree = ttk.Treeview(self.rule_frame, columns=('Field', 'Value'),
                                       show='headings', height=12)
        self.rule_tree.heading('Field', text='Field')
        self.rule_tree.heading('Value', text='Value')
        self.rule_tree.column('Field', width=250)
        self.rule_tree.column('Value', width=250)
        self.rule_tree.pack(fill='both', expand=True)

    def on_state_change(self, event=None):
        state = self.state_var.get().strip()
        categories = self.df_rules[self.df_rules['State / UT'].str.strip() == state]['Category'].str.strip().unique()
        needs_weight = 'Weight' in categories

        if needs_weight and not self.weight_visible:
            self.weight_label.pack(anchor='w', pady=(5, 2))
            self.weight_entry.pack(anchor='w', pady=(0, 8))
            self.weight_visible = True
        elif not needs_weight and self.weight_visible:
            self.weight_label.pack_forget()
            self.weight_entry.pack_forget()
            self.weight_visible = False

    def on_model_change(self, event=None):
        model = self.model_var.get().strip()
        variants = sorted(
            self.df_accessories[self.df_accessories['Model'].str.strip() == model]['Variant Name'].str.strip().unique()
        )
        self.variant_combo['values'] = variants
        if variants:
            self.variant_combo.set(variants[0])
        else:
            self.variant_combo.set('')

    def calculate(self):
        try:
            state = self.state_var.get().strip()
            model = self.model_var.get().strip()
            variant = self.variant_var.get().strip()
            ex_price = float(self.price_var.get())
            engine_cc = float(self.engine_var.get())
            weight_kg = float(self.weight_var.get())
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numeric values for price, engine capacity, and weight.")
            return

        if not state:
            messagebox.showerror("Input Error", "Please select a state.")
            return

        # ─── Find matching rule ───
        state_rules = self.df_rules[self.df_rules['State_Normalized'] == state.lower()].copy()
        if state_rules.empty:
            messagebox.showerror("No Rule", f"No rules found for state: {state}")
            return

        matched_rule = None
        for _, rule in state_rules.iterrows():
            category = str(rule.get('Category', '')).strip()
            op = str(rule.get('Conditional Operator', '')).strip().replace(" ", "")
            val1 = rule.get('Category Value1')
            val2 = rule.get('Category Value2')
            unit = str(rule.get('Unit of Measurement', '')).strip()
            is_without_gst = str(rule.get('IsWithOutGST', 'no')).strip().lower()
            gst_rate = rule.get('GST', 0)

            adj_price = ex_price
            if is_without_gst == 'yes' and gst_rate > 0:
                adj_price = ex_price / (1 + gst_rate)

            check_value = adj_price
            if category == 'Price' and unit == 'Lakh':
                check_value /= 100000
            elif category == 'Engine Capacity':
                check_value = engine_cc
            elif category == 'Weight':
                check_value = weight_kg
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
            messagebox.showerror("No Match", f"No matching rule for {state} with these vehicle details.")
            return

        # ─── Calculate ───
        rule = matched_rule
        is_without_gst = str(rule.get('IsWithOutGST', 'no')).strip().lower()
        gst_rate = rule.get('GST', 0)
        adj_price = ex_price
        if is_without_gst == 'yes' and gst_rate > 0:
            adj_price = ex_price / (1 + gst_rate)

        road_tax_val = rule['Road Tax']
        road_tax = road_tax_val * adj_price if road_tax_val < 1 else road_tax_val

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

        insurance_total, insurance_details = calculate_insurance(engine_cc, ex_price, self.df_insurance)

        acc_df = self.df_accessories[
            (self.df_accessories['Model'].str.strip().str.lower() == model.lower()) &
            (self.df_accessories['Variant Name'].str.strip().str.lower() == variant.lower())
        ]
        acc_total = acc_df['EX Showroom Price'].sum() if not acc_df.empty else 0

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
            'Accessories': round(acc_total, 2),
        }

        total_components = sum(components.values())
        total_orp = round(ex_price + total_components, 2)

        # ─── Update UI ───
        self.total_label.config(text=f"Total ORP: ₹{total_orp:,.0f}")

        # Breakdown table
        for item in self.breakdown_tree.get_children():
            self.breakdown_tree.delete(item)
        self.breakdown_tree.insert('', 'end', values=('Ex-Showroom Price', f'{ex_price:,.2f}'), tags=('header',))
        self.breakdown_tree.tag_configure('header', background='#eaf2f8')
        for k, v in components.items():
            if v != 0:
                self.breakdown_tree.insert('', 'end', values=(k, f'{v:,.2f}'))
        self.breakdown_tree.insert('', 'end', values=('─' * 30, '─' * 15))
        self.breakdown_tree.insert('', 'end', values=('TOTAL ORP', f'{total_orp:,.2f}'), tags=('total',))
        self.breakdown_tree.tag_configure('total', background='#d5f5e3', font=('Segoe UI', 10, 'bold'))

        # Insurance table
        for item in self.insurance_tree.get_children():
            self.insurance_tree.delete(item)
        for k, v in insurance_details.items():
            tag = ('total',) if k == 'Total Insurance' else ()
            self.insurance_tree.insert('', 'end', values=(k, f'{v:,.2f}'), tags=tag)
        self.insurance_tree.tag_configure('total', background='#d5f5e3', font=('Segoe UI', 10, 'bold'))

        # Accessories table
        for item in self.acc_tree.get_children():
            self.acc_tree.delete(item)
        if not acc_df.empty:
            for _, r in acc_df.iterrows():
                self.acc_tree.insert('', 'end', values=(
                    r['PRODUCT NAME'], r['Part No'], f"{r['EX Showroom Price']:,.2f}"
                ))
            self.acc_total_label.config(text=f"Total Accessories: ₹{acc_total:,.2f}")
        else:
            self.acc_total_label.config(text="No accessories found for this model/variant.")

        # Rule Details table
        for item in self.rule_tree.get_children():
            self.rule_tree.delete(item)
        self.rule_tree.insert('', 'end', values=('State', state))
        self.rule_tree.insert('', 'end', values=('Zone', rule.get('Zone', '')))
        self.rule_tree.insert('', 'end', values=('Category', rule.get('Category', '')))
        self.rule_tree.insert('', 'end', values=('Conditional Operator', rule.get('Conditional Operator', '')))
        self.rule_tree.insert('', 'end', values=('Category Value1', rule.get('Category Value1', '')))
        self.rule_tree.insert('', 'end', values=('Category Value2', rule.get('Category Value2', '')))
        self.rule_tree.insert('', 'end', values=('Unit of Measurement', rule.get('Unit of Measurement', '')))
        self.rule_tree.insert('', 'end', values=('IsWithOutGST', rule.get('IsWithOutGST', '')))
        self.rule_tree.insert('', 'end', values=('GST Rate', f"{gst_rate}"))
        if is_without_gst == 'yes':
            self.rule_tree.insert('', 'end', values=('GST-Adjusted Price', f"₹{adj_price:,.2f}"))
        self.rule_tree.insert('', 'end', values=('Road Tax Rate', f"{road_tax_val} ({'percentage' if road_tax_val < 1 else 'flat'})"))
        self.rule_tree.insert('', 'end', values=('Road Safety Tax Category', rst_category if rst_category else 'N/A'))
        self.rule_tree.insert('', 'end', values=('Modified Date', rule.get('Modified Date (YYYY-MM-DD)', '')))


if __name__ == '__main__':
    root = tk.Tk()
    app = ORPCalculatorApp(root)
    root.mainloop()
