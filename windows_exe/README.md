# ORP Calculator - Windows .exe Build

## How to Build the .exe

1. Open this folder on a **Windows machine** with Python 3.9+ installed
2. Double-click `build_exe.bat`
3. Wait 1-2 minutes for the build to complete
4. The `dist/` folder will contain everything ready to share

## What Gets Created

```
dist/
├── ORP Calculator.exe    ← Double-click to run (no Python needed)
├── orp_logic.xlsx        ← State rules data
├── insurance_logic.csv   ← Insurance logic data
├── accessories.csv       ← Accessories data
```

## How to Share

Zip the entire `dist/` folder and send it to your teammates.
They just unzip and double-click `ORP Calculator.exe`. No Python installation needed.

## Updating Data

To update the data, replace these files (keep the same names):
- `orp_logic.xlsx` — State-wise tax rules
- `insurance_logic.csv` — Insurance premium logic
- `accessories.csv` — Model/variant accessories

The files must be in the **same folder** as the .exe.
