import pandas as pd
import numpy as np
import os

np.random.seed(42)

# ── Reference Data ─────────────────────────────────────────────
departments = ["Finance", "HR", "Operations", "Strategy", "Data Analytics",
               "Engineering - Systems", "Engineering - Cyber",
               "Engineering - Aerospace", "Engineering - Electronics",
               "Engineering - Weapons Systems"]

grades = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5"]

salary_bands = {
    "Grade 1": (40000,  65000),
    "Grade 2": (65000,  95000),
    "Grade 3": (95000,  135000),
    "Grade 4": (135000, 185000),
    "Grade 5": (185000, 280000),
}

education_levels = [
    "High School / Diploma",
    "Bachelor's Degree",
    "Master's Degree",
    "PhD / Doctorate"
]

defence_skills = [
    "Systems Engineering", "Cyber Security", "Aerospace Engineering",
    "Electronics & Avionics", "Weapons Systems", "Defence Procurement",
    "Mission Planning", "Intelligence Analysis"
]

functional_skills = [
    "Financial Modelling", "HR Analytics", "Workforce Planning",
    "Operations Management", "Strategic Planning", "Data Analytics",
    "Project Management", "Risk Management"
]

grade_weights       = [0.25, 0.28, 0.22, 0.15, 0.10]
education_weights   = [0.10, 0.45, 0.35, 0.10]

n = 250

# ── Generate Base Data ─────────────────────────────────────────
df = pd.DataFrame({
    "employee_id":      [f"EMP{str(i).zfill(4)}" for i in range(1, n + 1)],
    "department":       np.random.choice(departments, size=n),
    "grade":            np.random.choice(grades, size=n, p=grade_weights),
    "education_level":  np.random.choice(education_levels, size=n, p=education_weights),
    "years_experience": np.random.randint(1, 30, size=n),
})

# ── Base Salary ────────────────────────────────────────────────
df["base_salary"] = df["grade"].apply(
    lambda g: round(np.random.uniform(*salary_bands[g]), -2)
)

# ── Primary Skill ──────────────────────────────────────────────
def assign_skill(dept):
    if "Engineering" in dept:
        return np.random.choice(defence_skills)
    else:
        return np.random.choice(functional_skills)

df["primary_skill"] = df["department"].apply(assign_skill)

# ── Skill Score (1-5) ──────────────────────────────────────────
df["skill_score"] = np.random.randint(1, 6, size=n)

# ── Save ───────────────────────────────────────────────────────
os.makedirs("data", exist_ok=True)
df.to_csv("data/employees.csv", index=False)

print(f"Generated {n} employee records.")
print(df.head(10))