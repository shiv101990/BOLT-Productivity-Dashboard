# BOLT Productivity Analytics & WFM Dashboard

A Streamlit + Python dashboard for exploring a WFM productivity workbook, including `.xlsb` files.

## Included
- Automatic loading of every workbook sheet
- Executive summary and numeric KPI exploration
- Agent/team ranking when recognizable columns exist
- Target vs actual achievement when those fields are detected
- Daily trend chart when a date field is detected
- Missing values, duplicates, data types and unique-value checks
- Filters for date, team/process and agent
- CSV export of filtered data and combined workbook sheets

## Run locally (Windows)
1. Install Python 3.10 or newer.
2. Extract this ZIP.
3. Open Command Prompt in the extracted folder.
4. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
5. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
6. Start the dashboard:
   ```bash
   streamlit run app.py
   ```
7. Upload `Productivity Report 30th Nov'26.xlsb` in the left sidebar.

## Important source-data note
The original SharePoint workbook was not available as a readable attachment in this build. The app therefore asks you to upload the workbook. It will ingest all sheets and display the actual records once uploaded. KPI names are detected from column headings; if your workbook uses unusual headings, inspect the "All Data" tab and adjust the names or mapping logic in `app.py`.

## Project profile
Project: BOLT Productivity Dashboard  
Business domain: WFM / BPO productivity analytics  
Primary workflow: report upload → multi-sheet ingestion → filtering → KPI analysis → export

## Suggested GitHub repository
`BOLT-Productivity-Dashboard`
