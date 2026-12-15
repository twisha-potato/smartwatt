SMARTWATT - SMART ELECTRICITY BILL CALCULATOR & ENERGY MONITOR

Requirements:
- Python 3.9 or newer
- Internet connection for installing packages

Installation:
1. Extract the SmartWatt project folder.
2. Open a terminal in the SmartWatt folder.
3. Install dependencies:
   pip install -r requirements.txt
4. Run the website:
   streamlit run app.py
5. Open the local address shown in the terminal (usually http://localhost:8501).

Notes:
- This is a frontend-focused academic demonstration.
- It uses Streamlit session state; no database or backend server is required.
- Sample consumption data is generated in the app.
- Tariff rates are illustrative and should not be represented as official provider rates.
- Bill history is kept for the current browser session only.
