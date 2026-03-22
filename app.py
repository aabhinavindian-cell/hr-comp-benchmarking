import streamlit as st
import pandas as pd
import numpy as np

# ── Page Config ───────────────────────────────────────────────
st.set_page_config(
    page_title="HR Compensation Benchmarking",
    page_icon="💰",
    layout="wide"
)

# ── Reference Data ────────────────────────────────────────────
GRADES = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5"]

SALARY_BANDS = {
    "Grade 1": {"p10": 40000, "p25": 47500, "p50": 52500, "p75": 58500, "p90": 65000},
    "Grade 2": {"p10": 65000, "p25": 72500, "p50": 80000, "p75": 88000, "p90": 95000},
    "Grade 3": {"p10": 95000, "p25": 107500, "p50": 115000, "p75": 125000, "p90": 135000},
    "Grade 4": {"p10": 135000, "p25": 147500, "p50": 160000, "p75": 172500, "p90": 185000},
    "Grade 5": {"p10": 185000, "p25": 207500, "p50": 232500, "p75": 257500, "p90": 280000},
}

DEPARTMENTS = [
    "Finance", "HR", "Operations", "Strategy", "Data Analytics",
    "Engineering - Systems", "Engineering - Cyber",
    "Engineering - Aerospace", "Engineering - Electronics",
    "Engineering - Weapons Systems"
]

EDUCATION_LEVELS = [
    "High School / Diploma",
    "Bachelor's Degree",
    "Master's Degree",
    "PhD / Doctorate"
]

DEFENCE_SKILLS = [
    "Systems Engineering", "Cyber Security", "Aerospace Engineering",
    "Electronics & Avionics", "Weapons Systems", "Defence Procurement",
    "Mission Planning", "Intelligence Analysis"
]

FUNCTIONAL_SKILLS = [
    "Financial Modelling", "HR Analytics", "Workforce Planning",
    "Operations Management", "Strategic Planning", "Data Analytics",
    "Project Management", "Risk Management"
]

EDUCATION_WEIGHT = {
    "High School / Diploma": 0.85,
    "Bachelor's Degree":     1.00,
    "Master's Degree":       1.10,
    "PhD / Doctorate":       1.18,
}

# ── Title ─────────────────────────────────────────────────────
st.title("💰 HR Compensation Benchmarking App")
st.markdown("Benchmark employee salaries against internal grade bands — factoring in experience, education, and skills.")
st.divider()

# ── Sidebar ───────────────────────────────────────────────────
st.sidebar.header("🔍 Filters")

selected_grade = st.sidebar.selectbox(
    "Filter by Grade", ["All Grades"] + GRADES
)
selected_dept = st.sidebar.selectbox(
    "Filter by Department", ["All Departments"] + DEPARTMENTS
)
selected_education = st.sidebar.selectbox(
    "Filter by Education Level", ["All Levels"] + EDUCATION_LEVELS
)
exp_range = st.sidebar.slider(
    "Years of Experience", min_value=0, max_value=30, value=(0, 30)
)
skill_score_min = st.sidebar.slider(
    "Minimum Skill Score", min_value=1, max_value=5, value=1
)

st.sidebar.divider()
st.sidebar.header("⚙️ Benchmarking Settings")

band_midpoint = st.sidebar.selectbox(
    "Compare salaries against",
    ["p50 (Midpoint)", "p25 (Lower Quartile)", "p75 (Upper Quartile)"]
)

reference_point = band_midpoint.split(" ")[0]

# ── Data Input ────────────────────────────────────────────────
st.subheader("📂 Step 1: Load Employee Data")

input_method = st.radio(
    "How would you like to input data?",
    ["Upload a CSV file", "Enter data manually"],
    horizontal=True
)

df = None

if input_method == "Upload a CSV file":
    uploaded_file = st.file_uploader(
        "Upload your employee CSV", type=["csv"],
        help="Required columns: employee_id, department, grade, education_level, years_experience, base_salary, primary_skill, skill_score"
    )
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.success(f"✅ Loaded {len(df)} employee records.")
        st.dataframe(df.head(10), use_container_width=True)

else:
    manual_data = st.data_editor(
        pd.DataFrame({
            "department":       ["Engineering - Cyber", "Finance"],
            "grade":            ["Grade 3", "Grade 2"],
            "education_level":  ["Master's Degree", "Bachelor's Degree"],
            "years_experience": [8, 5],
            "base_salary":      [110000, 75000],
            "primary_skill":    ["Cyber Security", "Financial Modelling"],
            "skill_score":      [4, 3],
        }),
        column_config={
            "department":       st.column_config.SelectboxColumn("Department", options=DEPARTMENTS, required=True),
            "grade":            st.column_config.SelectboxColumn("Grade", options=GRADES, required=True),
            "education_level":  st.column_config.SelectboxColumn("Education Level", options=EDUCATION_LEVELS, required=True),
            "years_experience": st.column_config.NumberColumn("Years Experience", min_value=0, max_value=40, step=1, required=True),
            "base_salary":      st.column_config.NumberColumn("Base Salary (AED)", min_value=0, step=1000, required=True),
            "primary_skill":    st.column_config.SelectboxColumn("Primary Skill", options=DEFENCE_SKILLS + FUNCTIONAL_SKILLS, required=True),
            "skill_score":      st.column_config.SelectboxColumn("Skill Score (1-5)", options=[1, 2, 3, 4, 5], required=True),
        },
        num_rows="dynamic",
        use_container_width=True
    )
    if manual_data is not None and len(manual_data) > 0:
        manual_data.insert(0, "employee_id",
            [f"MANUAL_{i+1:04d}" for i in range(len(manual_data))]
        )
        df = manual_data
        st.success(f"✅ {len(df)} employee records ready.")

# ── Everything below only runs when data is loaded ─────────────
if df is not None:

    # ── Data Summary ───────────────────────────────────────────
    st.divider()
    st.subheader("📊 Step 2: Data Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Employees", len(df))
    col2.metric("Departments", df["department"].nunique())
    col3.metric("Grades", df["grade"].nunique())
    col4.metric("Avg Skill Score", f"{df['skill_score'].mean():.1f} / 5")

    # ── Benchmarking Engine ────────────────────────────────────
    st.divider()
    st.subheader("🔬 Step 3: Benchmarking Engine")

    bdf = df.copy()

    # Band reference values
    bdf["band_p10"] = bdf["grade"].map(lambda g: SALARY_BANDS[g]["p10"])
    bdf["band_p25"] = bdf["grade"].map(lambda g: SALARY_BANDS[g]["p25"])
    bdf["band_p50"] = bdf["grade"].map(lambda g: SALARY_BANDS[g]["p50"])
    bdf["band_p75"] = bdf["grade"].map(lambda g: SALARY_BANDS[g]["p75"])
    bdf["band_p90"] = bdf["grade"].map(lambda g: SALARY_BANDS[g]["p90"])
    bdf["band_ref"]  = bdf["grade"].map(lambda g: SALARY_BANDS[g][reference_point])

    # Compa-ratio: actual salary vs reference point
    bdf["compa_ratio"] = (bdf["base_salary"] / bdf["band_ref"]).round(3)

    # Experience score: normalised 0-1 over 0-30 years
    bdf["exp_score"] = (bdf["years_experience"].clip(0, 30) / 30).round(3)

    # Education multiplier
    bdf["edu_weight"] = bdf["education_level"].map(EDUCATION_WEIGHT)

    # Skill score normalised 0-1
    bdf["skill_norm"] = ((bdf["skill_score"] - 1) / 4).round(3)

    # Composite positioning score (weighted)
    bdf["positioning_score"] = (
        bdf["compa_ratio"]  * 0.50 +
        bdf["exp_score"]    * 0.20 +
        bdf["edu_weight"]   * 0.15 +
        bdf["skill_norm"]   * 0.15
    ).round(3)

    # Pay position flag
    def pay_flag(row):
        cr = row["compa_ratio"]
        if cr < 0.90:
            return "🔴 Underpaid"
        elif cr > 1.10:
            return "🟡 Above Band"
        else:
            return "🟢 At Market"

    bdf["pay_position"] = bdf.apply(pay_flag, axis=1)

    # ── Apply Filters ──────────────────────────────────────────
    filtered = bdf.copy()
    if selected_grade != "All Grades":
        filtered = filtered[filtered["grade"] == selected_grade]
    if selected_dept != "All Departments":
        filtered = filtered[filtered["department"] == selected_dept]
    if selected_education != "All Levels":
        filtered = filtered[filtered["education_level"] == selected_education]
    filtered = filtered[
        (filtered["years_experience"] >= exp_range[0]) &
        (filtered["years_experience"] <= exp_range[1])
    ]
    filtered = filtered[filtered["skill_score"] >= skill_score_min]

    # ── Summary Flags ──────────────────────────────────────────
    total       = len(filtered)
    underpaid   = len(filtered[filtered["pay_position"] == "🔴 Underpaid"])
    at_market   = len(filtered[filtered["pay_position"] == "🟢 At Market"])
    above_band  = len(filtered[filtered["pay_position"] == "🟡 Above Band"])

    f1, f2, f3, f4 = st.columns(4)
    f1.metric("Employees in View", total)
    f2.metric("🔴 Underpaid", underpaid)
    f3.metric("🟢 At Market", at_market)
    f4.metric("🟡 Above Band", above_band)

    # ── Benchmarking Table ─────────────────────────────────────
    st.markdown("#### Employee Benchmarking Detail")

    display_cols = [
        "employee_id", "department", "grade", "education_level",
        "years_experience", "primary_skill", "skill_score",
        "base_salary", "band_p50", "compa_ratio",
        "positioning_score", "pay_position"
    ]

    display_df = filtered[display_cols].rename(columns={
        "employee_id":      "Employee ID",
        "department":       "Department",
        "grade":            "Grade",
        "education_level":  "Education",
        "years_experience": "Exp (Yrs)",
        "primary_skill":    "Primary Skill",
        "skill_score":      "Skill Score",
        "base_salary":      "Base Salary (AED)",
        "band_p50":         "Band Midpoint (AED)",
        "compa_ratio":      "Compa-Ratio",
        "positioning_score":"Positioning Score",
        "pay_position":     "Pay Position"
    })

    st.dataframe(display_df, use_container_width=True, hide_index=True)
    # ── Visualisations ─────────────────────────────────────────
    st.divider()
    st.subheader("📈 Step 4: Visualisations")

    import plotly.express as px
    import plotly.graph_objects as go

    tab1, tab2, tab3, tab4 = st.tabs([
        "Salary vs Experience",
        "Grade Band Distribution",
        "Pay Position by Department",
        "Skill Score vs Compa-Ratio"
    ])

    # ── Tab 1: Salary vs Experience ────────────────────────────
    with tab1:
        fig1 = px.scatter(
            filtered,
            x="years_experience",
            y="base_salary",
            color="pay_position",
            hover_data=["employee_id", "department", "grade",
                        "education_level", "primary_skill", "compa_ratio"],
            color_discrete_map={
                "🔴 Underpaid":   "#E74C3C",
                "🟢 At Market":   "#2ECC71",
                "🟡 Above Band":  "#F39C12"
            },
            title="Salary vs Years of Experience",
            labels={
                "years_experience": "Years of Experience",
                "base_salary":      "Base Salary (AED)",
                "pay_position":     "Pay Position"
            }
        )
        fig1.update_traces(marker=dict(size=8, opacity=0.8))
        fig1.update_layout(legend_title="Pay Position")
        st.plotly_chart(fig1, use_container_width=True)

    # ── Tab 2: Grade Band Distribution ────────────────────────
    with tab2:
        fig2 = go.Figure()

        colors = {
            "🔴 Underpaid":  "#E74C3C",
            "🟢 At Market":  "#2ECC71",
            "🟡 Above Band": "#F39C12"
        }

        for position, color in colors.items():
            subset = filtered[filtered["pay_position"] == position]
            if len(subset) > 0:
                fig2.add_trace(go.Box(
                    x=subset["grade"],
                    y=subset["base_salary"],
                    name=position,
                    marker_color=color,
                    boxpoints="outliers"
                ))

        # Overlay band boundaries per grade
        for grade, bands in SALARY_BANDS.items():
            fig2.add_shape(
                type="line",
                x0=grade, x1=grade,
                y0=bands["p10"], y1=bands["p90"],
                line=dict(color="navy", width=2, dash="dot"),
            )

        fig2.update_layout(
            title="Salary Distribution by Grade Band",
            xaxis_title="Grade",
            yaxis_title="Base Salary (AED)",
            boxmode="group",
            legend_title="Pay Position"
        )
        st.plotly_chart(fig2, use_container_width=True)
        st.caption("Dotted navy lines show the P10–P90 band range for each grade.")

    # ── Tab 3: Pay Position by Department ─────────────────────
    with tab3:
        dept_flags = filtered.groupby(
            ["department", "pay_position"]
        ).size().reset_index(name="count")

        fig3 = px.bar(
            dept_flags,
            x="department",
            y="count",
            color="pay_position",
            color_discrete_map={
                "🔴 Underpaid":   "#E74C3C",
                "🟢 At Market":   "#2ECC71",
                "🟡 Above Band":  "#F39C12"
            },
            title="Pay Position Breakdown by Department",
            labels={
                "department":   "Department",
                "count":        "Number of Employees",
                "pay_position": "Pay Position"
            },
            barmode="stack"
        )
        fig3.update_layout(
            xaxis_tickangle=-30,
            legend_title="Pay Position"
        )
        st.plotly_chart(fig3, use_container_width=True)

    # ── Tab 4: Skill Score vs Compa-Ratio ─────────────────────
    with tab4:
        fig4 = px.scatter(
            filtered,
            x="skill_score",
            y="compa_ratio",
            color="grade",
            size="years_experience",
            hover_data=["employee_id", "department",
                        "education_level", "base_salary"],
            title="Skill Score vs Compa-Ratio",
            labels={
                "skill_score":  "Skill Score (1-5)",
                "compa_ratio":  "Compa-Ratio",
                "grade":        "Grade",
                "years_experience": "Years of Experience"
            }
        )
        fig4.add_hline(
            y=1.0, line_dash="dash",
            line_color="grey",
            annotation_text="Band Midpoint (1.0)",
            annotation_position="top right"
        )
        fig4.add_hline(
            y=0.90, line_dash="dot",
            line_color="#E74C3C",
            annotation_text="Underpaid threshold (0.90)",
            annotation_position="bottom right"
        )
        fig4.add_hline(
            y=1.10, line_dash="dot",
            line_color="#F39C12",
            annotation_text="Above band threshold (1.10)",
            annotation_position="top right"
        )
        fig4.update_layout(legend_title="Grade")
        st.plotly_chart(fig4, use_container_width=True)
        st.caption("Bubble size = years of experience. Points above 1.10 are above band; below 0.90 are underpaid.")