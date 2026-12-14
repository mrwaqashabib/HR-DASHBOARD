# HR Workforce & Attrition Analytics Dashboard

An interactive Streamlit dashboard that transforms raw HR records into actionable workforce, performance, and attrition insights.

---

## Tech Stack & Libraries
* **Python** – Core programming language
* **Pandas** – Data loading, inspection, cleaning, and aggregation
* **Plotly Express** – Interactive charts, bar graphs, and histograms
* **Streamlit** – Web application framework and live sidebar filtering

---

## Project Workflow
1. **Data Inspection:** Audited the raw 5,000-row dataset to identify duplicate IDs, missing values, typos, and zero-variance columns.
2. **Data Cleaning (`clean_data.py`):**
   * Removed **16 duplicate `EmpID` records** (leaving 4,984 unique employees).
   * Standardized inconsistent `BusinessTravel` labels (`TravelRarely` -> `Travel_Rarely`).
   * Imputed **201 missing values** in `YearsWithCurrManager` using the median.
   * Dropped constant columns (`EmployeeCount`, `Over18`, `StandardWorkingHours`) and saved `cleaned_hr_data.csv`.
3. **Dashboard Development (`app.py`):** Connected the cleaned dataset to an interactive 5-tab Streamlit web app.

---

## Dashboard Features (`app.py`)

### 1. Real-Time Workforce Filtering
Filter the entire company dynamically by Department, Gender, Age Group, and OverTime status.

### 2. Executive KPI Summary
Track live headcount, attrition rate (~16.5%), retention rate (~83.5%), average age, and monthly income at a glance.

### 3. Departments & Ratios
Compare departmental headcount alongside percentage attrition rates to pinpoint high-turnover teams.

### 4. Age & Demographics
Analyze workforce age brackets and gender distributions across retained versus departed employees.

### 5. Progress & Performance Report
Evaluate salary hike percentages, satisfaction scores, and promotion lag across departments.

### 6. Attrition Deep-Dive & Employee Lookup
Identify high-risk job roles, measure overtime impact, look up exact `EmpID` records, and export filtered CSV reports.
