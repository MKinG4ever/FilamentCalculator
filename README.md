# 3D Printing Cost Calculator v1.0.2

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Version](https://img.shields.io/badge/Version-1.0.2-orange)

**Smart 3D Printing Cost Calculator** — Accurate cost estimation for filament, electricity, depreciation, and profit!

---

## Features

| Feature | Description |
|--------|-------------|
| **Filament Cost** | Based on weight (grams) or length (meters) |
| **Electricity Cost** | Based on printer power and print time |
| **Printer Depreciation** | With 1.1x multiplier for every 2 hours beyond 2 hours |
| **Profit Factor + Fixed Fee** | For final pricing |
| **Single / Multiple Items** | Support for large projects |
| **Auto-save Settings** | Stored in `options.json` |
| **Print History Log** | Saved in `print_logs.json` |
| **Comma-Separated Numbers** | High readability (e.g., `1,200,000.00`) |
| **Editable Results** | Modify amount, time, profit, and fixed fee live |

---

## How to Use

### 1. Page 1 – Filament Information
- **Enter** the filament **brand**, **material**, **diameter**, **spool weight**, **spool length**, and **price**.  
- All new values are **saved automatically** in `options.json` for future use.

---

### 2. Page 2 – Calculation Settings
- **Unit**: Choose **Gram** or **Meter** for filament usage.  
- **Profit Factor** (multiplier) and **Fixed Addition** (extra fee).  
- **Electricity Price** (per kWh), **Printer Power** (watts), **Printer Cost**, and **Printer Lifetime** (hours).  
- **Input Mode**:  
  - **Single** – one item.  
  - **Multiple** – define any number of items.

---

### 3. Page 3 – Results
- **Edit** any field (amount, print time, profit factor, or fixed fee) **in real time**.  
- All costs (filament, electricity, depreciation, total, profit, final price) are **recalculated instantly**.  
- Click **Save** to export the full report to `results.txt`.  

> **Tip**: Use the **Back** button to revise earlier inputs – all data is preserved across pages.

---

## Author

**MKinG**  
Assisted by **Grok AI**

---

## Installation & Run (Windows)

### Method 1: EXE File (Recommended)
1. Download `3D_Printing_Cost_Calculator.exe` from [Releases](https://github.com/USERNAME/3d-printing-cost-calculator/releases).
2. Run it — **No Python required!**

> `options.json` and `print_logs.json` will be created in the same folder.

---

### Method 2: Run from Source (Python)

```bash
# 1. Clone the repository
git clone https://github.com/USERNAME/3d-printing-cost-calculator.git
cd 3d-printing-cost-calculator

# 2. Make sure Python is installed
# https://python.org

# 3. Run the app
python filament_calculator.py
