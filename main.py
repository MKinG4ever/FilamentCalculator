import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import datetime

# Constants
VERSION = "1.0.2"
AUTHOR = "MKinG (with the \"Grok AI\" Assist)"
DEFAULT_FILAMENT_PRICES = ["1200000.00", "1650000.00", "2500000.00"]
DEFAULT_ELECTRICITY_PRICE_PER_KWH = 100000.00
DEFAULT_PRINTER_POWER_WATTS = 350.00
DEFAULT_PRINTER_COST = 50000000.00
DEFAULT_PRINTER_LIFETIME_HOURS = 5000.00


class FilamentCalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"3D Printing Cost Calculator v{VERSION}")
        self.geometry("800x600")
        self.configure(bg="#f0f2f5")

        # Default options for filament info, normalized to two decimal places
        self.default_brands = ["Generic/OEM", "eSUN", "Porima", "Polymaker"]
        self.default_materials = ["PLA", "ABS", "PETG"]
        self.default_diameters = ["1.75"]
        self.default_weights = ["1,000.00", "750.00", "500.00"]
        self.default_lengths = ["350.00", "330.00", "250.00", "165.00", "100.00"]
        self.default_prices = DEFAULT_FILAMENT_PRICES

        # Load saved options
        self.options_file = "options.json"
        self.load_options()

        # Current options for comboboxes (ensure unique values)
        self.brands = sorted(set(self.default_brands + self.saved_brands))
        self.materials = sorted(set(self.default_materials + self.saved_materials))
        self.diameters = sorted(set(self.default_diameters + self.saved_diameters))
        self.weights = sorted(set(self.default_weights + self.saved_weights))
        self.lengths = sorted(set(self.default_lengths + self.saved_lengths))
        self.prices = sorted(set(self.default_prices + self.saved_prices))

        # Data storage
        self.filament_info = {}
        self.calc_settings = {}
        self.amounts = []
        self.times = []
        self.results = []

        # Frames
        self.frame1 = tk.Frame(self, bg="#ffffff", bd=2, relief=tk.RAISED)
        self.frame2 = tk.Frame(self, bg="#ffffff", bd=2, relief=tk.RAISED)
        self.frame3 = tk.Frame(self, bg="#ffffff", bd=2, relief=tk.RAISED)

        self.style = ttk.Style()
        self.setup_styles()
        self.create_frame1()
        self.create_frame2()
        self.create_frame3()

        self.show_frame(self.frame1)

    @staticmethod
    def normalize_number(value):
        """
        Normalizes a numeric value to a string with two decimal places and adds commas for readability.
        :param value: Input value (string or float).
        :return: Normalized string (e.g., '1,200,000.00').
        """
        try:
            num = float(value)
            return f"{num:,.2f}"
        except (ValueError, TypeError):
            return value

    @staticmethod
    def log_to_json(filename, data):
        """
        Logs data to a JSON file, appending new entries.
        :param filename: Log file name.
        :param data: Data to log.
        """
        try:
            with open(filename, "a") as f:
                json.dump(data, f)
                f.write("\n")
            print(f"Logged to {filename}.")
        except IOError:
            print("Error logging.")

    def setup_styles(self):
        """
        Configures the ttk styles for consistent UI appearance.
        """
        self.style.configure("TLabel", font=("Arial", 14), background="#ffffff")
        self.style.configure("TCombobox", font=("Arial", 12))
        self.style.configure("TEntry", font=("Arial", 12))
        self.style.configure("TButton", font=("Arial", 12, "bold"), padding=10)
        self.style.configure("TRadiobutton", font=("Arial", 12), background="#ffffff")
        self.style.map("TButton",
                       background=[("active", "#d3d3d3"), ("!active", "#d3d3d3")],
                       foreground=[("active", "#000000"), ("!active", "#000000")])

    def load_options(self):
        """
        Loads saved combobox options from JSON file, ensuring uniqueness with normalization.
        """
        if os.path.exists(self.options_file):
            with open(self.options_file, 'r') as f:
                data = json.load(f)
                self.saved_brands = list(set(data.get('brands', [])))
                self.saved_materials = list(set(data.get('materials', [])))
                self.saved_diameters = list(set(self.normalize_number(x) for x in data.get('diameters', [])))
                self.saved_weights = list(set(self.normalize_number(x) for x in data.get('weights', [])))
                self.saved_lengths = list(set(self.normalize_number(x) for x in data.get('lengths', [])))
                self.saved_prices = list(set(self.normalize_number(x) for x in data.get('prices', [])))
        else:
            self.saved_brands = []
            self.saved_materials = []
            self.saved_diameters = []
            self.saved_weights = []
            self.saved_lengths = []
            self.saved_prices = []

    def save_options(self):
        """
        Saves combobox options to JSON file for persistence.
        """
        data = {
            'brands': self.saved_brands,
            'materials': self.saved_materials,
            'diameters': self.saved_diameters,
            'weights': self.saved_weights,
            'lengths': self.saved_lengths,
            'prices': self.saved_prices
        }
        with open(self.options_file, 'w') as f:
            json.dump(data, f)

    def add_to_options(self, category, value):
        """
        Adds new values to saved options if not already present, updates lists.
        :param category: Category like 'brand', 'material', etc.
        :param value: Value to add (string).
        """
        normalized_value = self.normalize_number(value) if category in ['diameter', 'weight', 'length',
                                                                        'price'] else value
        if category == 'brand' and value not in self.saved_brands and value not in self.default_brands:
            self.saved_brands.append(value)
            self.brands = sorted(set(self.default_brands + self.saved_brands))
        elif category == 'material' and value not in self.saved_materials and value not in self.default_materials:
            self.saved_materials.append(value)
            self.materials = sorted(set(self.default_materials + self.saved_materials))
        elif category == 'diameter' and normalized_value not in self.saved_diameters and normalized_value not in self.default_diameters:
            self.saved_diameters.append(normalized_value)
            self.diameters = sorted(set(self.default_diameters + self.saved_diameters))
        elif category == 'weight' and normalized_value not in self.saved_weights and normalized_value not in self.default_weights:
            self.saved_weights.append(normalized_value)
            self.weights = sorted(set(self.default_weights + self.saved_weights))
        elif category == 'length' and normalized_value not in self.saved_lengths and normalized_value not in self.default_lengths:
            self.saved_lengths.append(normalized_value)
            self.lengths = sorted(set(self.default_lengths + self.saved_lengths))
        elif category == 'price' and normalized_value not in self.saved_prices and normalized_value not in self.default_prices:
            self.saved_prices.append(normalized_value)
            self.prices = sorted(set(self.default_prices + self.saved_prices))
        self.save_options()

    def show_frame(self, frame):
        """
        Shows the specified frame and hides others.
        :param frame: The frame to display.
        """
        self.frame1.pack_forget()
        self.frame2.pack_forget()
        self.frame3.pack_forget()
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

    def create_frame1(self):
        """
        Creates the first frame for filament information input with default values.
        """
        title = tk.Label(self.frame1, text="Filament Information", font=("Arial", 16, "bold"), bg="#ffffff")
        title.pack(pady=(10, 20))

        container = tk.Frame(self.frame1, bg="#ffffff")
        container.pack(fill=tk.BOTH, padx=50)

        # Brand
        tk.Label(container, text="Brand", bg="#ffffff").grid(row=0, column=0, sticky="e", pady=5)
        self.brand_combo = ttk.Combobox(container, values=self.brands, width=30)
        self.brand_combo.set("Generic/OEM" if self.brands else "")
        self.brand_combo.grid(row=0, column=1, pady=5, padx=10)

        # Material
        tk.Label(container, text="Material", bg="#ffffff").grid(row=1, column=0, sticky="e", pady=5)
        self.material_combo = ttk.Combobox(container, values=self.materials, width=30)
        self.material_combo.set("PLA" if self.materials else "")
        self.material_combo.grid(row=1, column=1, pady=5, padx=10)

        # Diameter
        tk.Label(container, text="Diameter (mm)", bg="#ffffff").grid(row=2, column=0, sticky="e", pady=5)
        self.diameter_combo = ttk.Combobox(container, values=self.diameters, width=30)
        self.diameter_combo.set("1.75" if self.diameters else "")
        self.diameter_combo.grid(row=2, column=1, pady=5, padx=10)

        # Weight
        tk.Label(container, text="Spool Weight (grams)", bg="#ffffff").grid(row=3, column=0, sticky="e", pady=5)
        self.weight_combo = ttk.Combobox(container, values=self.weights, width=30)
        self.weight_combo.set("1,000.00" if self.weights else "")
        self.weight_combo.grid(row=3, column=1, pady=5, padx=10)

        # Length
        tk.Label(container, text="Spool Length (meters)", bg="#ffffff").grid(row=4, column=0, sticky="e", pady=5)
        self.length_combo = ttk.Combobox(container, values=self.lengths, width=30)
        self.length_combo.set("330.00" if self.lengths else "")
        self.length_combo.grid(row=4, column=1, pady=5, padx=10)

        # Price
        tk.Label(container, text="Spool Price", bg="#ffffff").grid(row=5, column=0, sticky="e", pady=5)
        self.price_combo = ttk.Combobox(container, values=self.prices, width=30)
        self.price_combo.set("1,200,000.00" if self.prices else "")
        self.price_combo.grid(row=5, column=1, pady=5, padx=10)

        # Button
        btn_frame = tk.Frame(self.frame1, bg="#ffffff")
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Next", command=self.next_to_frame2).pack()

    def next_to_frame2(self):
        """
        Validates filament info inputs and proceeds to frame 2.
        """
        try:
            brand = self.brand_combo.get().strip()
            material = self.material_combo.get().strip()
            diameter = self.diameter_combo.get().strip()
            weight = float(self.weight_combo.get().strip().replace(',', ''))
            length = float(self.length_combo.get().strip().replace(',', ''))
            price = float(self.price_combo.get().strip().replace(',', ''))

            if not brand or not material or not diameter or weight <= 0 or length <= 0 or price <= 0:
                raise ValueError("Invalid input")

            self.add_to_options('brand', brand)
            self.add_to_options('material', material)
            self.add_to_options('diameter', self.normalize_number(diameter))
            self.add_to_options('weight', self.normalize_number(weight))
            self.add_to_options('length', self.normalize_number(length))
            self.add_to_options('price', self.normalize_number(price))

            self.filament_info = {
                'brand': brand,
                'material': material,
                'diameter': float(diameter),
                'weight': weight,
                'length': length,
                'price': price
            }
            self.show_frame(self.frame2)
        except ValueError:
            messagebox.showerror("Error", "Please enter valid positive numbers and selections.")

    def create_frame2(self):
        """
        Creates the second frame for calculation settings with a scrollbar.
        """
        title = tk.Label(self.frame2, text="Calculation Settings", font=("Arial", 16, "bold"), bg="#ffffff")
        title.pack(pady=(10, 20))

        self.frame2_canvas = tk.Canvas(self.frame2, bg="#ffffff")
        self.frame2_scrollbar = tk.Scrollbar(self.frame2, orient="vertical", command=self.frame2_canvas.yview)
        self.frame2_scrollable_frame = tk.Frame(self.frame2_canvas, bg="#ffffff")

        self.frame2_canvas.configure(yscrollcommand=self.frame2_scrollbar.set)

        self.frame2_scrollbar.pack(side="right", fill="y")
        self.frame2_canvas.pack(side="left", fill="both", expand=True, padx=10)
        self.frame2_canvas.create_window((0, 0), window=self.frame2_scrollable_frame, anchor="nw")

        self.frame2_scrollable_frame.bind("<Configure>",
                                          lambda e: self.frame2_canvas.configure(
                                              scrollregion=self.frame2_canvas.bbox("all")))

        container = tk.Frame(self.frame2_scrollable_frame, bg="#ffffff")
        container.pack(fill=tk.BOTH, padx=50)

        # Unit
        tk.Label(container, text="Unit for Filament Usage", bg="#ffffff").grid(row=0, column=0, sticky="e", pady=5)
        self.unit_var = tk.StringVar(value="Gram")
        ttk.Radiobutton(container, text="Gram", value="Gram", variable=self.unit_var).grid(row=0, column=1, sticky="w",
                                                                                           padx=10)
        ttk.Radiobutton(container, text="Meter", value="Meter", variable=self.unit_var).grid(row=0, column=2,
                                                                                             sticky="w")

        # Profit Factor
        tk.Label(container, text="Profit Factor (multiplier)", bg="#ffffff").grid(row=1, column=0, sticky="e", pady=5)
        self.profit_entry = ttk.Entry(container, width=30)
        self.profit_entry.insert(0, "1.50")
        self.profit_entry.grid(row=1, column=1, columnspan=2, pady=5, padx=10)

        # Fixed Addition
        tk.Label(container, text="Fixed Addition", bg="#ffffff").grid(row=2, column=0, sticky="e", pady=5)
        self.fixed_entry = ttk.Entry(container, width=30)
        self.fixed_entry.insert(0, "5,000.00")
        self.fixed_entry.grid(row=2, column=1, columnspan=2, pady=5, padx=10)

        # Electricity Price
        tk.Label(container, text="Electricity Price (per kWh)", bg="#ffffff").grid(row=3, column=0, sticky="e", pady=5)
        self.elec_price_entry = ttk.Entry(container, width=30)
        self.elec_price_entry.insert(0, f"{DEFAULT_ELECTRICITY_PRICE_PER_KWH:,.2f}")
        self.elec_price_entry.grid(row=3, column=1, columnspan=2, pady=5, padx=10)

        # Printer Power
        tk.Label(container, text="Printer Power (watts)", bg="#ffffff").grid(row=4, column=0, sticky="e", pady=5)
        self.power_entry = ttk.Entry(container, width=30)
        self.power_entry.insert(0, f"{DEFAULT_PRINTER_POWER_WATTS:,.2f}")
        self.power_entry.grid(row=4, column=1, columnspan=2, pady=5, padx=10)

        # Printer Cost
        tk.Label(container, text="Printer Cost", bg="#ffffff").grid(row=5, column=0, sticky="e", pady=5)
        self.printer_cost_entry = ttk.Entry(container, width=30)
        self.printer_cost_entry.insert(0, f"{DEFAULT_PRINTER_COST:,.2f}")
        self.printer_cost_entry.grid(row=5, column=1, columnspan=2, pady=5, padx=10)

        # Lifetime Hours
        tk.Label(container, text="Printer Lifetime (hours)", bg="#ffffff").grid(row=6, column=0, sticky="e", pady=5)
        self.lifetime_entry = ttk.Entry(container, width=30)
        self.lifetime_entry.insert(0, f"{DEFAULT_PRINTER_LIFETIME_HOURS:,.2f}")
        self.lifetime_entry.grid(row=6, column=1, columnspan=2, pady=5, padx=10)

        # Input Mode
        tk.Label(container, text="Input Mode", bg="#ffffff").grid(row=7, column=0, sticky="e", pady=5)
        self.mode_var = tk.StringVar(value="Single")
        ttk.Radiobutton(container, text="Single", value="Single", variable=self.mode_var,
                        command=self.toggle_input_mode).grid(row=7, column=1, sticky="w", padx=10)
        ttk.Radiobutton(container, text="Multiple", value="Multiple", variable=self.mode_var,
                        command=self.toggle_input_mode).grid(row=7, column=2, sticky="w")

        # Single Input
        self.single_frame = tk.Frame(container, bg="#ffffff")
        tk.Label(self.single_frame, text="Filament Amount", bg="#ffffff").pack(anchor="w")
        self.single_amount_entry = ttk.Entry(self.single_frame, width=30)
        self.single_amount_entry.pack(pady=5)
        tk.Label(self.single_frame, text="Print Time (hours)", bg="#ffffff").pack(anchor="w")
        self.single_time_entry = ttk.Entry(self.single_frame, width=30)
        self.single_time_entry.pack(pady=5)
        self.single_frame.grid(row=8, column=0, columnspan=3)

        # Multiple Input
        self.multiple_frame = tk.Frame(container, bg="#ffffff")
        tk.Label(self.multiple_frame, text="Number of Items", bg="#ffffff").pack(anchor="w")
        self.num_items_entry = ttk.Entry(self.multiple_frame, width=30)
        self.num_items_entry.pack(pady=5)
        ttk.Button(self.multiple_frame, text="Set Items", command=self.set_multiple_items).pack(pady=5)
        self.items_container = tk.Frame(self.multiple_frame, bg="#ffffff")
        self.items_container.pack(fill=tk.X, pady=5)

        # Buttons
        btn_frame = tk.Frame(self.frame2_scrollable_frame, bg="#ffffff")
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="Back", command=lambda: self.show_frame(self.frame1)).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Next", command=self.next_to_frame3).pack(side=tk.LEFT, padx=10)

    def toggle_input_mode(self):
        """
        Toggles between single and multiple input modes, showing/hiding frames.
        """
        if self.mode_var.get() == "Single":
            self.single_frame.grid(row=8, column=0, columnspan=3)
            self.multiple_frame.grid_forget()
        else:
            self.single_frame.grid_forget()
            self.multiple_frame.grid(row=8, column=0, columnspan=3)
            if self.amounts:
                self.num_items_entry.delete(0, tk.END)
                self.num_items_entry.insert(0, str(len(self.amounts)))
                self.set_multiple_items(restore=True)

    def set_multiple_items(self, restore=False):
        """
        Sets up input fields for multiple items, optionally restoring previous values.
        :param restore: If True, restore from self.amounts and self.times.
        """
        try:
            if not restore:
                num = int(self.num_items_entry.get())
                if num <= 0:
                    raise ValueError
                self.amount_entries = [None] * num
                self.time_entries = [None] * num
            else:
                num = len(self.amounts)
                self.amount_entries = [None] * num
                self.time_entries = [None] * num

            for widget in self.items_container.winfo_children():
                widget.destroy()

            for i in range(num):
                frame = tk.Frame(self.items_container, bg="#ffffff")
                tk.Label(frame, text=f"Item {i + 1} Amount", bg="#ffffff").pack(side=tk.LEFT)
                amount_entry = ttk.Entry(frame, width=15)
                if restore and i < len(self.amounts):
                    amount_entry.insert(0, f"{self.amounts[i]:,.2f}")
                amount_entry.pack(side=tk.LEFT, padx=5)

                tk.Label(frame, text="Print Time (h)", bg="#ffffff").pack(side=tk.LEFT)
                time_entry = ttk.Entry(frame, width=15)
                if restore and i < len(self.times):
                    time_entry.insert(0, f"{self.times[i]:,.2f}")
                time_entry.pack(side=tk.LEFT, padx=5)

                frame.pack(fill=tk.X, pady=2)
                self.amount_entries[i] = amount_entry
                self.time_entries[i] = time_entry
        except ValueError:
            messagebox.showerror("Error", "Enter a positive integer for number of items.")

    def next_to_frame3(self):
        """
        Validates calculation settings, gathers inputs, calculates results, and shows frame 3.
        """
        try:
            unit = self.unit_var.get()
            profit_factor = float(self.profit_entry.get().replace(',', ''))
            fixed_addition = float(self.fixed_entry.get().replace(',', ''))
            elec_price = float(self.elec_price_entry.get().replace(',', ''))
            power = float(self.power_entry.get().replace(',', ''))
            printer_cost = float(self.printer_cost_entry.get().replace(',', ''))
            lifetime = float(self.lifetime_entry.get().replace(',', ''))
            mode = self.mode_var.get()

            if profit_factor <= 0 or elec_price < 0 or power <= 0 or printer_cost < 0 or lifetime <= 0:
                raise ValueError("Invalid input values")

            self.calc_settings = {
                'unit': unit,
                'profit_factor': profit_factor,
                'fixed_addition': fixed_addition,
                'elec_price': elec_price,
                'power': power,
                'printer_cost': printer_cost,
                'lifetime': lifetime,
                'mode': mode
            }

            if mode == "Single":
                amount = float(self.single_amount_entry.get().replace(',', ''))
                time = float(self.single_time_entry.get().replace(',', ''))
                if amount <= 0 or time <= 0:
                    raise ValueError
                self.amounts = [amount]
                self.times = [time]
            else:
                self.amounts = []
                self.times = []
                for a_entry, t_entry in zip(self.amount_entries, self.time_entries):
                    if a_entry is None or t_entry is None:
                        continue
                    amt = float(a_entry.get().replace(',', ''))
                    tm = float(t_entry.get().replace(',', ''))
                    if amt <= 0 or tm <= 0:
                        raise ValueError("Amounts and times must be positive")
                    self.amounts.append(amt)
                    self.times.append(tm)

            self.calculate_results()
            self.show_frame(self.frame3)
            self.update_results_display()
        except ValueError as e:
            messagebox.showerror("Error", str(e) or "Please enter valid positive numbers.")

    def calculate_filament_cost(self, amount):
        """
        Calculates filament cost for a given amount.
        :param amount: Filament used (grams or meters).
        :return: Cost.
        """
        denominator = self.filament_info['weight'] if self.calc_settings['unit'] == "Gram" else self.filament_info[
            'length']
        base_price = self.filament_info['price'] / denominator
        return base_price * amount

    def calculate_electricity_cost(self, time):
        """
        Calculates electricity cost for print time.
        :param time: Print time in hours.
        :return: Cost.
        """
        energy_kwh = (self.calc_settings['power'] / 1000) * time
        return energy_kwh * self.calc_settings['elec_price']

    def calculate_depreciation_cost(self, time):
        """
        Calculates depreciation cost for print time, applying a 1.1 multiplier for every 2 hours if time exceeds 2 hours.
        :param time: Print time in hours.
        :return: Cost.
        """
        lifetime = self.calc_settings['lifetime']
        if lifetime <= 0:
            return 0.0
        cost_per_hour = self.calc_settings['printer_cost'] / lifetime
        if time > 2:
            # Apply 1.1 multiplier for each complete 2-hour period
            extra_hours = time - 2
            periods = max(0, int(extra_hours // 2))
            multiplier = 1.1 ** periods
            return cost_per_hour * time * multiplier
        return cost_per_hour * time

    def calculate_results(self):
        """
        Calculates results for all items using modular cost functions.
        """
        profit_factor = self.calc_settings['profit_factor']
        fixed_addition = self.calc_settings['fixed_addition']

        self.results = []
        for i in range(len(self.amounts)):
            amount = self.amounts[i]
            time = self.times[i]
            filament_cost = self.calculate_filament_cost(amount)
            elec_cost = self.calculate_electricity_cost(time)
            dep_cost = self.calculate_depreciation_cost(time)
            total_cost = filament_cost + elec_cost + dep_cost
            price_with_profit = total_cost * profit_factor
            final_price = price_with_profit + fixed_addition
            self.results.append({
                'item': i + 1,
                'amount': amount,
                'time': time,
                'filament_cost': filament_cost,
                'elec_cost': elec_cost,
                'dep_cost': dep_cost,
                'total_cost': total_cost,
                'profit_factor': profit_factor,
                'fixed_addition': fixed_addition,
                'with_profit': price_with_profit,
                'final_price': final_price
            })

    def create_frame3(self):
        """
        Creates the third frame for displaying and editing results.
        """
        title = tk.Label(self.frame3, text="Calculation Results", font=("Arial", 16, "bold"), bg="#ffffff")
        title.pack(pady=(10, 20))

        self.results_canvas = tk.Canvas(self.frame3, bg="#ffffff")
        self.results_frame = tk.Frame(self.results_canvas, bg="#ffffff")
        self.scrollbar = tk.Scrollbar(self.frame3, orient="vertical", command=self.results_canvas.yview)
        self.results_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.results_canvas.pack(side="left", fill="both", expand=True, padx=10)
        self.results_canvas.create_window((0, 0), window=self.results_frame, anchor="nw")

        self.results_frame.bind("<Configure>",
                                lambda e: self.results_canvas.configure(scrollregion=self.results_canvas.bbox("all")))

        # Total Label
        self.total_label = tk.Label(self.frame3, text="Total Final Price: 0.00", font=("Arial", 12, "bold"),
                                    bg="#ffffff")
        self.total_label.pack(pady=10)

        btn_frame = tk.Frame(self.frame3, bg="#ffffff")
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Back", command=self.back_to_frame2).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Save", command=self.save_results).pack(side=tk.LEFT, padx=10)

    def update_results_display(self):
        """
        Updates the display of results in frame 3, with editable fields, alternating row colors, and proper alignment.
        """
        for widget in self.results_frame.winfo_children():
            widget.destroy()

        headers = ["Item", "Amount", "Time (h)", "Profit Factor", "Fixed Addition", "Filament Cost", "Elec Cost",
                   "Dep Cost", "Total Cost", "With Profit", "Final Price"]
        header_frame = tk.Frame(self.results_frame, bg="#e9ecef")
        for col, header in enumerate(headers):
            tk.Label(header_frame, text=header, font=("Arial", 11, "bold"), bg="#e9ecef", relief=tk.RIDGE,
                     width=12).grid(row=0, column=col, sticky="nsew")
        header_frame.pack(fill=tk.X)

        # Configure column weights to ensure even distribution
        for i in range(len(headers)):
            header_frame.grid_columnconfigure(i, weight=1, uniform="table")

        self.edit_entries = []
        for row, res in enumerate(self.results, start=1):
            frame = tk.Frame(self.results_frame, bg="#ffffff" if row % 2 == 0 else "#f0f0f0")
            tk.Label(frame, text=str(res['item']), bg="#ffffff" if row % 2 == 0 else "#f0f0f0", relief=tk.RIDGE,
                     width=12).grid(row=0, column=0, sticky="nsew")
            amount_entry = ttk.Entry(frame, width=12)
            amount_entry.insert(0, f"{res['amount']:,.2f}")
            amount_entry.grid(row=0, column=1, sticky="nsew")
            amount_entry.bind("<KeyRelease>", lambda e, r=row - 1: self.update_result(r))

            time_entry = ttk.Entry(frame, width=12)
            time_entry.insert(0, f"{res['time']:,.2f}")
            time_entry.grid(row=0, column=2, sticky="nsew")
            time_entry.bind("<KeyRelease>", lambda e, r=row - 1: self.update_result(r))

            profit_entry = ttk.Entry(frame, width=12)
            profit_entry.insert(0, f"{res['profit_factor']:,.2f}")
            profit_entry.grid(row=0, column=3, sticky="nsew")
            profit_entry.bind("<KeyRelease>", lambda e, r=row - 1: self.update_result(r))

            fixed_entry = ttk.Entry(frame, width=12)
            fixed_entry.insert(0, f"{res['fixed_addition']:,.2f}")
            fixed_entry.grid(row=0, column=4, sticky="nsew")
            fixed_entry.bind("<KeyRelease>", lambda e, r=row - 1: self.update_result(r))

            filament_label = tk.Label(frame, text=f"{res['filament_cost']:,.2f}",
                                      bg="#ffffff" if row % 2 == 0 else "#f0f0f0", relief=tk.RIDGE, width=12)
            filament_label.grid(row=0, column=5, sticky="nsew")

            elec_label = tk.Label(frame, text=f"{res['elec_cost']:,.2f}", bg="#ffffff" if row % 2 == 0 else "#f0f0f0",
                                  relief=tk.RIDGE, width=12)
            elec_label.grid(row=0, column=6, sticky="nsew")

            dep_label = tk.Label(frame, text=f"{res['dep_cost']:,.2f}", bg="#ffffff" if row % 2 == 0 else "#f0f0f0",
                                 relief=tk.RIDGE, width=12)
            dep_label.grid(row=0, column=7, sticky="nsew")

            total_label = tk.Label(frame, text=f"{res['total_cost']:,.2f}", bg="#ffffff" if row % 2 == 0 else "#f0f0f0",
                                   relief=tk.RIDGE, width=12)
            total_label.grid(row=0, column=8, sticky="nsew")

            with_profit_label = tk.Label(frame, text=f"{res['with_profit']:,.2f}",
                                         bg="#ffffff" if row % 2 == 0 else "#f0f0f0", relief=tk.RIDGE, width=12)
            with_profit_label.grid(row=0, column=9, sticky="nsew")

            final_label = tk.Label(frame, text=f"{res['final_price']:,.2f}",
                                   bg="#ffffff" if row % 2 == 0 else "#f0f0f0",
                                   relief=tk.RIDGE, width=12)
            final_label.grid(row=0, column=10, sticky="nsew")

            # Configure column weights for each row frame
            for i in range(len(headers)):
                frame.grid_columnconfigure(i, weight=1, uniform="table")

            frame.pack(fill=tk.X, pady=1)
            self.edit_entries.append(
                (amount_entry, time_entry, profit_entry, fixed_entry, filament_label, elec_label, dep_label,
                 total_label, with_profit_label, final_label))

        self.update_total()

    def update_result(self, index):
        """
        Updates a single result row based on edited values.
        :param index: Index of the item to update.
        """
        try:
            amount = float(self.edit_entries[index][0].get().replace(',', ''))
            time = float(self.edit_entries[index][1].get().replace(',', ''))
            profit_factor = float(self.edit_entries[index][2].get().replace(',', ''))
            fixed_addition = float(self.edit_entries[index][3].get().replace(',', ''))

            if amount <= 0 or time <= 0 or profit_factor <= 0:
                raise ValueError

            filament_cost = self.calculate_filament_cost(amount)
            elec_cost = self.calculate_electricity_cost(time)
            dep_cost = self.calculate_depreciation_cost(time)
            total_cost = filament_cost + elec_cost + dep_cost
            price_with_profit = total_cost * profit_factor
            final_price = price_with_profit + fixed_addition

            self.edit_entries[index][4].config(text=f"{filament_cost:,.2f}")
            self.edit_entries[index][5].config(text=f"{elec_cost:,.2f}")
            self.edit_entries[index][6].config(text=f"{dep_cost:,.2f}")
            self.edit_entries[index][7].config(text=f"{total_cost:,.2f}")
            self.edit_entries[index][8].config(text=f"{price_with_profit:,.2f}")
            self.edit_entries[index][9].config(text=f"{final_price:,.2f}")

            self.results[index].update({
                'amount': amount,
                'time': time,
                'filament_cost': filament_cost,
                'elec_cost': elec_cost,
                'dep_cost': dep_cost,
                'total_cost': total_cost,
                'profit_factor': profit_factor,
                'fixed_addition': fixed_addition,
                'with_profit': price_with_profit,
                'final_price': final_price
            })

            self.update_total()
        except ValueError:
            pass

    def update_total(self):
        """
        Updates the total final price display.
        """
        total = sum(res['final_price'] for res in self.results)
        self.total_label.config(text=f"Total Final Price: {total:,.2f}")

    def back_to_frame2(self):
        """
        Goes back to frame 2, restoring settings from results.
        """
        self.amounts = [res['amount'] for res in self.results]
        self.times = [res['time'] for res in self.results]
        if self.results:
            self.calc_settings['profit_factor'] = self.results[0]['profit_factor']
            self.calc_settings['fixed_addition'] = self.results[0]['fixed_addition']
        self.profit_entry.delete(0, tk.END)
        self.profit_entry.insert(0, f"{self.calc_settings['profit_factor']:,.2f}")
        self.fixed_entry.delete(0, tk.END)
        self.fixed_entry.insert(0, f"{self.calc_settings['fixed_addition']:,.2f}")
        if self.calc_settings['mode'] == "Single":
            self.single_amount_entry.delete(0, tk.END)
            self.single_amount_entry.insert(0, f"{self.amounts[0]:,.2f}")
            self.single_time_entry.delete(0, tk.END)
            self.single_time_entry.insert(0, f"{self.times[0]:,.2f}")
        self.show_frame(self.frame2)

    def save_results(self):
        """
        Saves results to text file and logs to JSON for tracking.
        """
        with open("results.txt", "w") as f:
            f.write(f"3D Printing Cost Calculator v{VERSION} by {AUTHOR}\n")
            for res in self.results:
                f.write(f"Item {res['item']}: Amount={res['amount']:,.2f}, Time={res['time']:,.2f}h, "
                        f"Profit Factor={res['profit_factor']:,.2f}, Fixed Addition={res['fixed_addition']:,.2f}, "
                        f"Filament Cost={res['filament_cost']:,.2f}, Elec Cost={res['elec_cost']:,.2f}, "
                        f"Dep Cost={res['dep_cost']:,.2f}, Total Cost={res['total_cost']:,.2f}, "
                        f"With Profit={res['with_profit']:,.2f}, Final Price={res['final_price']:,.2f}\n")
            total = sum(res['final_price'] for res in self.results)
            f.write(f"\nTotal Final Price: {total:,.2f}\n")
        messagebox.showinfo("Saved", "Results saved to results.txt")

        # Log to JSON
        log_data = {
            "version": VERSION,
            "author": AUTHOR,
            "timestamp": datetime.datetime.now().isoformat(),
            "filament_info": self.filament_info,
            "calc_settings": self.calc_settings,
            "results": self.results,
            "total": total
        }
        self.log_to_json("print_logs.json", log_data)


if __name__ == "__main__":
    app = FilamentCalculator()
    app.mainloop()
