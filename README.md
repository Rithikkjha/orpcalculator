# ORP Calculator

On-Road Price calculator for TVS vehicles across Indian states.

## Quick Start

### Option A: Streamlit Web App (Mac / Windows — needs Python)

**Mac:** Double-click `start_mac.command`

> If it says "permission denied", open Terminal in this folder and run:
> ```
> chmod +x start_mac.command
> ```

**Windows:** Double-click `start_windows.bat`

> Requires Python 3.9+ installed with "Add to PATH" checked.

The app will open in your browser at **http://localhost:8501**

### Option B: Windows Desktop App (.exe — no Python needed)

1. On a Windows machine, open the `windows_exe/` folder
2. Double-click `build_exe.bat` (one-time, needs Python)
3. Share the generated `dist/` folder — teammates just double-click the `.exe`

See `windows_exe/README.md` for details.

## Data Files

To update the data, simply replace these files (keep the same names):

| File | Description |
|------|-------------|
| `orp_logic.xlsx` | State-wise tax rules, fees, and conditions |
| `insurance_logic.csv` | Insurance premium calculation logic by engine capacity |
| `accessories.csv` | Model + variant wise accessory list with prices |

## Folder Structure

```
orp_calculator/
├── app.py                  # Streamlit web app
├── requirements.txt        # Python dependencies (Streamlit)
├── start_mac.command       # Mac launcher (double-click)
├── start_windows.bat       # Windows launcher (Streamlit)
├── orp_logic.xlsx          # State rules data
├── insurance_logic.csv     # Insurance data
├── accessories.csv         # Accessories data
├── README.md               # This file
└── windows_exe/            # Windows .exe build
    ├── orp_desktop.py      # Tkinter desktop app
    ├── build_exe.bat       # Run on Windows to create .exe
    ├── requirements.txt    # Build dependencies
    ├── orp_logic.xlsx      # Data (copied to dist/)
    ├── insurance_logic.csv # Data (copied to dist/)
    ├── accessories.csv     # Data (copied to dist/)
    └── README.md           # Build instructions
```
