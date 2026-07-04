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
    Looks for Interview_Questions.xlsx first, then scans the csv/ dir.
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
            if f_lower.endswith(".csv") or f_lower.endswith(".xlsx") or f_lower.endswith(".xls"):
                if not any(k in f_lower for k in ["full_", "seed_", "coding_"]):
                    return get_path(f)
    return None


def standardize_columns(df, custom_mappings, default_role="Software Engineer"):
    """
    Renames columns and ensures the final df has:
      title, body, role, category, difficulty, skill

    'skill' is the sub-topic column (e.g. Python, React, PostgreSQL).
    It defaults to empty string when the source has no equivalent column.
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
        if q_cols:
            df = df.rename(columns={q_cols[0]: 'title'})
        else:
            df['title'] = ""

    # body
    if 'body' not in df.columns:
        a_cols = [c for c in df.columns if 'answer' in c.lower() or 'body' in c.lower()]
        if a_cols:
            df = df.rename(columns={a_cols[0]: 'body'})
        else:
            df['body'] = "No answer provided."

    # role
    if 'role' not in df.columns:
        df['role'] = default_role

    # category
    if 'category' not in df.columns:
        cat_cols = [c for c in df.columns if 'category' in c.lower() or 'topic' in c.lower()]
        if cat_cols:
            df = df.rename(columns={cat_cols[0]: 'category'})
        else:
            df['category'] = "Technical"

    # difficulty
    if 'difficulty' not in df.columns:
        diff_cols = [c for c in df.columns if 'difficulty' in c.lower() or 'level' in c.lower()]
        if diff_cols:
            df = df.rename(columns={diff_cols[0]: 'difficulty'})
        else:
            df['difficulty'] = "Medium"

    # skill  ← NEW: sub-topic column preserved from source
    if 'skill' not in df.columns:
        df['skill'] = ""

    return df[['title', 'body', 'role', 'category', 'difficulty', 'skill']]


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

    # ── 1. Software Questions (optional file) ────────────────────────────────
    path_sw = get_path("Software_Questions.csv")
    if os.path.exists(path_sw):
        df_sw = safe_read_file(path_sw)
        print(f"   Software_Questions.csv → {len(df_sw)} rows")
        df_sw = standardize_columns(df_sw, {
            "title":      ["Question"],
            "body":       ["Answer"],
            "category":   ["Category"],
            "difficulty": ["Difficulty"],
            "skill":      ["Skill", "Sub-topic", "Topic"],
        }, default_role="Software Engineer")
        dataframes.append(df_sw)
    else:
        print("   Skipping: 'Software_Questions.csv' not found (optional).")

    # ── 2. Data Science Concepts ──────────────────────────────────────────────
    path_ds = get_path("1170_data_science_concepts.csv")
    if os.path.exists(path_ds):
        df_ds = safe_read_file(path_ds)
        print(f"   1170_data_science_concepts.csv → {len(df_ds)} rows")
        df_ds = standardize_columns(df_ds, {
            "title": ["Question"],
            "body":  ["Answer"],
        }, default_role="Data Scientist")
        # All rows are AI/ML concepts — set consistent category & skill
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
            "skill":      ["Skill", "Sub-topic", "Topic"],   # ← PRESERVED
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
        # category values here are Machine Learning / Deep Learning / Data Science
        # → clean script will collapse them into 'AI & ML'
        df_bank['body'] = "No answer provided."
        dataframes.append(df_bank)
    else:
        print("   Skipping: 'coding_interview_question_bank.csv' not found.")

    # ── 5. Full Interview Questions Dataset ──────────────────────────────────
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

    # Standardize common fields
    master_df['source']     = 'curated'
    master_df['difficulty'] = master_df['difficulty'].fillna('Medium').astype(str).str.strip().str.capitalize()
    master_df['role']       = master_df['role'].fillna('General').astype(str).str.strip().str.title()
    master_df['category']   = master_df['category'].fillna('Technical').astype(str).str.strip()
    master_df['skill']      = master_df['skill'].fillna('').astype(str).str.strip()

    output_path = get_path("seed_interview_questions.csv")
    master_df.to_csv(output_path, index=False, encoding='utf-8')
    print(f"\n✅ Saved → {output_path}  ({len(master_df)} rows)")
    print("\nCategory breakdown:")
    print(master_df['category'].value_counts().to_string())


if __name__ == "__main__":
    refine_quiz_questions()
    refine_interview_questions()