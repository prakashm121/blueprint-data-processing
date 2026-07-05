import pandas as pd
import os

CSV_DIR = "csv"

def get_path(filename):
    return os.path.join(CSV_DIR, filename)


def safe_read_file(file_path):
    """
    Detects xlsx vs csv and loads safely, strips whitespace from all headers.
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext in ['.xlsx', '.xls']:
        print(f"Reading Excel file: {os.path.basename(file_path)}...")
        df = pd.read_excel(file_path)
    else:
        print(f"Reading CSV file: {os.path.basename(file_path)}...")
        try:
            df = pd.read_csv(file_path, encoding='utf-8')
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='cp1252', errors='replace') as f:
                df = pd.read_csv(f)

    df.columns = df.columns.str.strip()
    return df


def find_large_interview_file():
    """
    Looks for Interview_Questions.xlsx first, then scans csv/ for any file
    whose name contains both 'interview' and 'question' (case-insensitive),
    skipping generated/seed files.
    """
    direct_path = get_path("Interview_Questions.xlsx")
    if os.path.exists(direct_path):
        return direct_path

    if not os.path.exists(CSV_DIR):
        print(f"Error: The directory '{CSV_DIR}' does not exist!")
        return None

    for f in os.listdir(CSV_DIR):
        f_lower = f.lower()
        if "interview" in f_lower and "question" in f_lower:
            if f_lower.endswith((".csv", ".xlsx", ".xls")):
                # Skip auto-generated / seed files
                if not any(k in f_lower for k in ["full_", "seed_", "coding_"]):
                    return get_path(f)
    return None


def standardize_columns(df, custom_mappings, default_role="Software Engineer"):
    """
    Renames source columns to the standard schema:
      title, body, role, category, difficulty, skill

    'skill' holds the sub-topic value (e.g. Python, React, PostgreSQL).
    Falls back to empty string when the source has no equivalent column.
    """
    df.columns = df.columns.str.strip()
    col_map_lower = {c.lower(): c for c in df.columns}

    rename_dict = {}
    for target, sources in custom_mappings.items():
        for src in sources:
            if src.lower() in col_map_lower:
                rename_dict[col_map_lower[src.lower()]] = target
                break

    df = df.rename(columns=rename_dict)

    # title
    if 'title' not in df.columns:
        q_cols = [c for c in df.columns if 'question' in c.lower()]
        df = df.rename(columns={q_cols[0]: 'title'}) if q_cols else df.assign(title="")

    # body
    if 'body' not in df.columns:
        a_cols = [c for c in df.columns if 'answer' in c.lower() or 'body' in c.lower()]
        df = df.rename(columns={a_cols[0]: 'body'}) if a_cols else df.assign(body="No answer provided.")

    # role
    if 'role' not in df.columns:
        df['role'] = default_role

    # category
    if 'category' not in df.columns:
        cat_cols = [c for c in df.columns if 'category' in c.lower() or 'topic' in c.lower()]
        df = df.rename(columns={cat_cols[0]: 'category'}) if cat_cols else df.assign(category="Technical")

    # difficulty
    if 'difficulty' not in df.columns:
        diff_cols = [c for c in df.columns if 'difficulty' in c.lower() or 'level' in c.lower()]
        df = df.rename(columns={diff_cols[0]: 'difficulty'}) if diff_cols else df.assign(difficulty="Medium")

    # skill
    if 'skill' not in df.columns:
        df['skill'] = ""

    return df[['title', 'body', 'role', 'category', 'difficulty', 'skill']]


# ─────────────────────────────────────────────────────────────────────────────
# VALID CATEGORIES — single source of truth used by map_category()
# ─────────────────────────────────────────────────────────────────────────────
VALID_CATEGORIES = [
    "AI & ML", "Backend", "Behavioral", "Blockchain", "Core Subjects",
    "DSA", "Data Analytics & BI", "Database", "DevOps", "Emerging Tech",
    "Frontend", "Programming Languages", "Security & Networking",
    "System Design", "Testing & QA", "UI/UX & Design",
]


def map_category(cat):
    """
    Normalises any raw category string from any source file into one of the
    VALID_CATEGORIES.  Returns 'Technical' only as a last resort.
    """
    c = str(cat).strip().lower()

    # 1. Exact case-insensitive match — handles already-clean values
    for vc in VALID_CATEGORIES:
        if c == vc.lower():
            return vc

    # 2. System Design  (check before generic 'design' rule below)
    if "system de" in c or "systems de" in c:
        return "System Design"

    # 3. Frontend
    if "front-end" in c or "front end" in c or "web dev" in c:
        return "Frontend"

    # 4. Backend
    if any(x in c for x in ("back-end", "back end", "full-stack",
                              "full stack", "distributed system", "web & api")):
        return "Backend"

    # 5. AI & ML  (long phrases before short 'ai' guard)
    if any(x in c for x in ("machine le", "deep learn", "data science",
                              "artificial intell", "data engineering")):
        return "AI & ML"
    if c in ("ai", "ai & ml"):
        return "AI & ML"

    # 6. DSA
    if "data struct" in c or "algorithm" in c:
        return "DSA"

    # 7. Security & Networking
    if any(x in c for x in ("securit", "network", "cyber")):
        return "Security & Networking"

    # 8. DevOps
    if any(x in c for x in ("devops", "version control", "tools & ecosystem")):
        return "DevOps"

    # 9. Database
    if "database" in c or "data eng" in c:
        return "Database"

    # 10. Programming Languages
    if any(x in c for x in ("language", "general program", "low-level")):
        return "Programming Languages"

    # 11. Data Analytics & BI
    if any(x in c for x in ("analytic", "business intell")):
        return "Data Analytics & BI"
    if c in ("bi", "data analytics & bi"):
        return "Data Analytics & BI"

    # 12. Testing & QA
    if any(x in c for x in ("test", "quality assur")):
        return "Testing & QA"
    if c == "qa":
        return "Testing & QA"

    # 13. UI/UX & Design  (after System Design check)
    if any(x in c for x in ("ui/ux", "ui & ux", " ux", "ux ")):
        return "UI/UX & Design"
    if c in ("ux", "ui/ux & design"):
        return "UI/UX & Design"

    # 14. Core Subjects
    if any(x in c for x in ("core", "mandatory", "operating system")):
        return "Core Subjects"
    if c == "os":
        return "Core Subjects"

    # 15. Emerging Tech
    if any(x in c for x in ("emerging", "blockchain", "web3", "ar", "vr", "iot")):
        return "Emerging Tech"

    # 16. Fallback
    return "Technical"


# ─────────────────────────────────────────────────────────────────────────────
# REFINE FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def refine_quiz_questions():
    print("--- 1. Refining Practice Quiz (MCQ) Data ---")
    file_path = get_path("Placement_Interview_Quiz_Questions.csv")

    if not os.path.exists(file_path):
        print(f"Skipping: {file_path} not found.\n")
        return

    df = safe_read_file(file_path)
    df = df.dropna(subset=['question', 'answer'])
    df = df.rename(columns={
        "A": "option_a", "B": "option_b", "C": "option_c", "D": "option_d",
        "answer": "correct_ans"
    })

    final_cols = ["section", "topic", "difficulty", "question",
                  "option_a", "option_b", "option_c", "option_d", "correct_ans"]

    output_path = get_path("seed_quiz_questions.csv")
    df[final_cols].to_csv(output_path, index=False, encoding='utf-8')
    print(f"Processed {len(df)} quiz questions → {output_path}\n")


def refine_interview_questions():
    print("--- 2. Refining Question Bank (Open-ended) Data ---")
    dataframes = []

    # ── 1. Software Questions CSV ─────────────────────────────────────────────
    # Supports both "Software Questions.csv" (space) and "Software_Questions.csv"
    sw_candidates = ["Software Questions.csv", "Software_Questions.csv"]
    path_sw = next((get_path(n) for n in sw_candidates if os.path.exists(get_path(n))), None)

    if path_sw:
        df_sw = safe_read_file(path_sw)
        print(f"   {os.path.basename(path_sw)} → {len(df_sw)} rows")
        df_sw = standardize_columns(df_sw, {
            "title":      ["Question"],
            "body":       ["Answer"],
            "category":   ["Category"],
            "difficulty": ["Difficulty"],
            "skill":      ["Skill", "Sub-topic", "Topic"],
        }, default_role="Software Engineer")
        dataframes.append(df_sw)
    else:
        print("   Skipping: 'Software Questions.csv' not found (optional).")

    # ── 2. Data Science Concepts ──────────────────────────────────────────────
    path_ds = get_path("1170_data_science_concepts.csv")
    if os.path.exists(path_ds):
        df_ds = safe_read_file(path_ds)
        print(f"   1170_data_science_concepts.csv → {len(df_ds)} rows")
        df_ds = standardize_columns(df_ds, {
            "title": ["Question"],
            "body":  ["Answer"],
        }, default_role="Data Scientist")
        df_ds['category'] = 'AI & ML'
        df_ds['skill']    = 'Data Science Concepts'
        dataframes.append(df_ds)
    else:
        print("   Skipping: '1170_data_science_concepts.csv' not found.")

    # ── 3. Interview Questions xlsx (large primary file) ──────────────────────
    path_excel = find_large_interview_file()
    if path_excel and os.path.exists(path_excel):
        df_excel = safe_read_file(path_excel)
        print(f"   {os.path.basename(path_excel)} → {len(df_excel)} rows")
        df_excel = standardize_columns(df_excel, {
            "title":      ["Question"],
            "body":       ["Expected Answer", "Answer"],
            "category":   ["Category"],
            "difficulty": ["Level", "Difficulty"],
            "skill":      ["Skill", "Sub-topic", "Topic"],
        }, default_role="Software Engineer")
        dataframes.append(df_excel)
    else:
        print("   Skipping: Interview_Questions.xlsx not found.")

    # ── 4. Coding Interview Question Bank ────────────────────────────────────
    path_bank = get_path("coding_interview_question_bank.csv")
    if os.path.exists(path_bank):
        df_bank = safe_read_file(path_bank)
        print(f"   coding_interview_question_bank.csv → {len(df_bank)} rows")
        df_bank = standardize_columns(df_bank, {
            "title":      ["question"],
            "category":   ["category"],
            "difficulty": ["difficulty"],
        }, default_role="Data Scientist")
        df_bank['body'] = "No answer provided."
        dataframes.append(df_bank)
    else:
        print("   Skipping: 'coding_interview_question_bank.csv' not found.")

    # ── 5. Full Interview Questions Dataset ───────────────────────────────────
    path_full = get_path("full_interview_questions_dataset.csv")
    if os.path.exists(path_full):
        df_full = safe_read_file(path_full)
        print(f"   full_interview_questions_dataset.csv → {len(df_full)} rows")
        df_full = standardize_columns(df_full, {
            "title":      ["question"],
            "category":   ["category"],
            "difficulty": ["difficulty"],
            "role":       ["role"],
        })
        df_full['body'] = "No answer provided."
        dataframes.append(df_full)
    else:
        print("   Skipping: 'full_interview_questions_dataset.csv' not found.")

    if not dataframes:
        print("\nError: No interview data files found in the 'csv' folder!")
        return

    print("\nMerging datasets...")
    master_df = pd.concat(dataframes, ignore_index=True)

    # Drop rows with no question text
    before = len(master_df)
    master_df = master_df.dropna(subset=['title'])
    dropped = before - len(master_df)
    if dropped:
        print(f"Dropped {dropped} rows with missing question title.")

    # Fill missing body answers
    master_df['body'] = master_df['body'].fillna('No answer provided.')
    master_df['body'] = master_df['body'].replace('', 'No answer provided.')

    # Standardize common fields
    master_df['source']     = 'curated'
    master_df['difficulty'] = master_df['difficulty'].fillna('Medium').astype(str).str.strip().str.capitalize()
    master_df['role']       = master_df['role'].fillna('General').astype(str).str.strip().str.title()
    master_df['skill']      = master_df['skill'].fillna('').astype(str).str.strip()

    # ── Apply unified category mapping ────────────────────────────────────────
    master_df['category'] = master_df['category'].fillna('Technical').astype(str).str.strip()
    master_df['category'] = master_df['category'].apply(map_category)

    output_path = get_path("seed_interview_questions.csv")
    master_df.to_csv(output_path, index=False, encoding='utf-8')

    print(f"\n✅ Saved → {output_path}  ({len(master_df)} rows)")
    print("\nCategory breakdown:")
    print(master_df['category'].value_counts().to_string())
    print("\nRun 'python clean_seed_interview_questions.py' next.")


if __name__ == "__main__":
    refine_quiz_questions()
    refine_interview_questions()