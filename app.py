import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="HR Analytics Dashboard", page_icon="📊", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("cleaned_hr_data.csv")
    df["Attrition_Flag"] = df["Attrition"].apply(lambda x: 1 if x == "Yes" else 0)
    return df

df = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filter Workforce")
selected_dept = st.sidebar.multiselect(
    "Department", options=sorted(df["Department"].unique()), default=sorted(df["Department"].unique())
)
selected_gender = st.sidebar.multiselect(
    "Gender", options=sorted(df["Gender"].unique()), default=sorted(df["Gender"].unique())
)
selected_age_group = st.sidebar.multiselect(
    "Age Group", options=sorted(df["AgeGroup"].unique()), default=sorted(df["AgeGroup"].unique())
)
selected_overtime = st.sidebar.multiselect(
    "OverTime", options=sorted(df["OverTime"].unique()), default=sorted(df["OverTime"].unique())
)

filtered_df = df[
    (df["Department"].isin(selected_dept)) &
    (df["Gender"].isin(selected_gender)) &
    (df["AgeGroup"].isin(selected_age_group)) &
    (df["OverTime"].isin(selected_overtime))
]

# --- HEADER & METHODOLOGY BOX ---
st.title("HR Workforce & Attrition Analytics Dashboard")


# --- TOP KPI METRICS ---
total_emp = len(filtered_df)
attrition_count = int(filtered_df["Attrition_Flag"].sum())
retained_count = total_emp - attrition_count
attrition_rate = (attrition_count / total_emp * 100) if total_emp > 0 else 0
retention_rate = 100 - attrition_rate if total_emp > 0 else 0
avg_age = filtered_df["Age"].mean() if total_emp > 0 else 0
avg_income = filtered_df["MonthlyIncome"].mean() if total_emp > 0 else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Employees", f"{total_emp:,}")
k2.metric("Employees Left", f"{attrition_count:,}", f"{attrition_rate:.1f}% Attrition", delta_color="inverse")
k3.metric("Retained Employees", f"{retained_count:,}", f"{retention_rate:.1f}% Retention")
k4.metric("Average Age", f"{avg_age:.1f} yrs")
k5.metric("Avg Monthly Income", f"${avg_income:,.0f}")

st.divider()

# --- 5 STRUCTURED TABS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Departments & Ratios",
    "2. Age & Demographics",
    "3. Progress & Performance",
    "4. Attrition Deep-Dive",
    "5. Employee Lookup & Data"
])

# TAB 1: DEPARTMENTS
with tab1:
    c1, c2 = st.columns(2)
    with c1:
        dept_counts = filtered_df["Department"].value_counts().reset_index()
        dept_counts.columns = ["Department", "Employees"]
        fig_dept = px.bar(
            dept_counts, x="Department", y="Employees", text="Employees",
            title="Headcount by Department", color="Department"
        )
        fig_dept.update_traces(textposition="outside")
        st.plotly_chart(fig_dept, use_container_width=True)

    with c2:
        dept_attr = filtered_df.groupby("Department").agg(
            Total=("EmpID", "count"),
            Left=("Attrition_Flag", "sum")
        ).reset_index()
        dept_attr["Attrition Rate (%)"] = (dept_attr["Left"] / dept_attr["Total"] * 100).round(1)
        fig_dept_attr = px.bar(
            dept_attr, x="Department", y="Attrition Rate (%)", text="Attrition Rate (%)",
            title="Attrition Rate (%) by Department", color="Attrition Rate (%)",
            color_continuous_scale="Reds"
        )
        fig_dept_attr.update_traces(textposition="outside")
        st.plotly_chart(fig_dept_attr, use_container_width=True)

    st.subheader("Department Headcount & Retention Breakdown")
    dept_table = filtered_df.groupby("Department").agg(
        Total_Employees=("EmpID", "count"),
        Active=("Attrition", lambda x: (x == "No").sum()),
        Left=("Attrition", lambda x: (x == "Yes").sum()),
        Avg_Age=("Age", "mean"),
        Avg_Income=("MonthlyIncome", "mean"),
        Avg_Tenure_Yrs=("YearsatCompany", "mean")
    ).reset_index()
    dept_table["Retention_%"] = (dept_table["Active"] / dept_table["Total_Employees"] * 100).round(2)
    dept_table["Attrition_%"] = (dept_table["Left"] / dept_table["Total_Employees"] * 100).round(2)
    st.dataframe(dept_table.style.format({
        "Avg_Age": "{:.1f}",
        "Avg_Income": "${:,.0f}",
        "Avg_Tenure_Yrs": "{:.1f}",
        "Retention_%": "{:.2f}%",
        "Attrition_%": "{:.2f}%"
    }), use_container_width=True)

# TAB 2: AGE & DEMOGRAPHICS
with tab2:
    c1, c2 = st.columns(2)
    with c1:
        age_grp = filtered_df.groupby(["AgeGroup", "Attrition"]).size().reset_index(name="Count")
        fig_age = px.bar(
            age_grp, x="AgeGroup", y="Count", color="Attrition", barmode="group",
            title="Headcount & Attrition by Age Group",
            color_discrete_map={"No": "#2E86C1", "Yes": "#E74C3C"}
        )
        st.plotly_chart(fig_age, use_container_width=True)

    with c2:
        fig_hist = px.histogram(
            filtered_df, x="Age", nbins=20, color="Gender",
            title="Age Distribution by Gender", marginal="box"
        )
        st.plotly_chart(fig_hist, use_container_width=True)

# TAB 3: PROGRESS & PERFORMANCE REPORT
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        fig_perf = px.histogram(
            filtered_df, x="SalaryHike %", color="PerformanceRating", barmode="group",
            title="Salary Hike % by Performance Rating"
        )
        st.plotly_chart(fig_perf, use_container_width=True)

    with c2:
        prog_dept = filtered_df.groupby("Department")[[
            "YearsatCompany", "YearsinCurrentRole", "YearsSincePromotion"
        ]].mean().reset_index()
        fig_prog = px.bar(
            prog_dept, x="Department",
            y=["YearsatCompany", "YearsinCurrentRole", "YearsSincePromotion"],
            barmode="group", title="Average Career Tenure & Promotion Lag (Years)"
        )
        st.plotly_chart(fig_prog, use_container_width=True)

    st.subheader("Employee Satisfaction & Work-Life Balance Scores (Scale 1–4)")
    sat_cols = ["JobSatisfaction", "EnvironmentSatisfaction", "RelationshipSatisfaction", "WorkLifeBalance", "JobInvolvement"]
    sat_df = filtered_df.groupby("Department")[sat_cols].mean().round(2).reset_index()
    st.dataframe(sat_df, use_container_width=True)

# TAB 4: ATTRITION DEEP-DIVE
with tab4:
    c1, c2 = st.columns(2)
    with c1:
        role_attr = filtered_df.groupby("JobRole").agg(
            Total=("EmpID", "count"),
            Left=("Attrition_Flag", "sum")
        ).reset_index()
        role_attr["Attrition %"] = (role_attr["Left"] / role_attr["Total"] * 100).round(1)
        role_attr = role_attr.sort_values("Attrition %", ascending=True)
        fig_role = px.bar(
            role_attr, x="Attrition %", y="JobRole", orientation="h", text="Attrition %",
            title="Attrition Rate (%) by Job Role"
        )
        st.plotly_chart(fig_role, use_container_width=True)

    with c2:
        ot_attr = filtered_df.groupby(["OverTime", "Attrition"]).size().reset_index(name="Count")
        fig_ot = px.bar(
            ot_attr, x="OverTime", y="Count", color="Attrition", barmode="group",
            title="Impact of OverTime on Attrition",
            color_discrete_map={"No": "#2E86C1", "Yes": "#E74C3C"}
        )
        st.plotly_chart(fig_ot, use_container_width=True)

# TAB 5: EMPLOYEE LOOKUP & EXPORT
with tab5:
    st.subheader("Search Specific Employee Record")
    search_id = st.text_input("Enter EmpID (e.g., VK2970):", "")
    if search_id:
        match = df[df["EmpID"].str.upper() == search_id.strip().upper()]
        st.dataframe(match, use_container_width=True)
    else:
        st.dataframe(filtered_df.drop(columns=["Attrition_Flag"]).head(50), use_container_width=True)

    csv_export = filtered_df.drop(columns=["Attrition_Flag"]).to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Clean Data (CSV)",
        data=csv_export,
        file_name="filtered_hr_report.csv",
        mime="text/csv"
    )
