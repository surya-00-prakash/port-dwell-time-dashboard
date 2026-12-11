# Port Dwell-Time Dashboard

Live app: https://port-dwell-time-dashboard-bkxu9kwvsztscjalnzudou.streamlit.app

An interactive Streamlit dashboard for container dwell time at Indian ports (import and export cycles), built from the NLDS Logistics Data Bank financial-year analytics reports.

## What it shows

- **KPIs:** PAN India import and export dwell time and container volume, with change versus the previous year.
- **Trend:** port-wise dwell time for FY2022-23 to FY2025-26, with the 61.6-hour benchmark marked.
- **Ranking:** ports sorted by dwell time for the selected year, coloured by region.
- **Container share:** each port's share of national container count (FY2024-25 and FY2025-26).
- **Data table and CSV download** of the filtered data.

## Data

| File | Contents |
|---|---|
| `data/port_dwell_time_fy.csv` | Port-wise import and export dwell hours by fiscal year |
| `data/container_share.csv` | Port share of national container count (%) |
| `data/pan_india_kpis.csv` | PAN India container volume and dwell time |

Source: NLDS Logistics Data Bank, FY2024-25 and FY2025-26 analytics reports (port dwell tables, container distribution charts and LDB at a glance). Figures are transcribed from the report tables.

Notes:
- New Mangalore dwell time excludes free time at the port from May 2024 onward (marked with * in the reports).
- Gangavaram is only reported for FY2025-26.
- The calendar-year reports (2023 and 2024) use a different period and unit (TEU), so they are not mixed into this dataset.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Project layout

```
app.py                  Streamlit dashboard
data/                   CSV files used by the app
requirements.txt        Python dependencies
```
