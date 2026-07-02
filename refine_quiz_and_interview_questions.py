import pandas as pd
import os

CSV_DIR = "csv"

def get_path(filename):
    return os.path.join(CSV_DIR, filename)

def safe_read_file(file_path):
    """
    Smart file reader: Automatically detects if a file is an Excel (.xlsx/.xls) 
    or a CSV file and loads it safely without crashing on bad characters.
    """
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext in ['.xlsx', '.xls']:
        print(f"Reading Excel file format: {os.path.basename(file_path)}...")
        df = pd.read_excel(file_path)
    else:
        print(f"Reading CSV file format: {os.path.basename(file_path)}...")
        try:
            df = pd.read_csv(file_path, encoding='utf-8')
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='cp1252', errors='replace') as f:
                df = pd.read_csv(f)
    
    # Automatically strip hidden whitespaces from all column headers
    df.columns = df.columns.str.strip()
    return df

def find_large_interview_file():
    """
    Looks specifically for Interview_Questions.xlsx first, then falls back 
    to scanning while explicitly avoiding other specific known files.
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
    Safely renames columns based on case-insensitive matching and ensures
    the final dataframe contains exactly: title, body, role, category, difficulty.
    """
    df.columns = df.columns.str.strip()
    col_mapping = {c.lower(): c for c in df.columns}
    
    rename_dict = {}
    for target, sources in custom_mappings.items():
        for src in sources:
            if src.lower() in col_mapping:
                rename_dict[col_mapping[src.lower()]] = target
                break
                
    df = df.rename(columns=rename_dict)
    
    if 'title' not in df.columns:
        question_cols = [c for c in df.columns if 'question' in c.lower()]
        if question_cols:
            df = df.rename(columns={question_cols[0]: 'title'})
        else:
            df['title'] = ""
            
    if 'body' not in df.columns:
        answer_cols = [c for c in df.columns if 'answer' in c.lower() or 'body' in c.lower()]
        if answer_cols:
            df = df.rename(columns={answer_cols[0]: 'body'})
        else:
            df['body'] = "No answer provided."
            
    if 'role' not in df.columns:
        df['role'] = default_role
        
    # Check if a category column already exists or was explicitly mapped
    if 'category' not in df.columns:
        cat_cols = [c for c in df.columns if 'category' in c.lower() or 'topic' in c.lower()]
        if cat_cols:
            df = df.rename(columns={cat_cols[0]: 'category'})
        else:
            # If it explicitly doesn't have a category column, mark it as Technical
            df['category'] = "Technical"
            
    if 'difficulty' not in df.columns:
        diff_cols = [c for c in df.columns if 'difficulty' in c.lower() or 'level' in c.lower()]
        if diff_cols:
            df = df.rename(columns={diff_cols[0]: 'difficulty'})
        else:
            df['difficulty'] = "Medium"
            
    return df[['title', 'body', 'role', 'category', 'difficulty']]

def refine_quiz_questions():
    print("--- 1. Refining Practice Quiz (MCQ) Data ---")
    file_path = get_path("Placement_Interview_Quiz_Questions.csv")
    
    if not os.path.exists(file_path):
        print(f"Skipping: {file_path} not found.\n")
        return

    df = safe_read_file(file_path)
    df = df.dropna(subset=['question', 'answer'])
    df = df.rename(columns={
        "A": "option_a", "B": "option_b", "C": "option_c", "D": "option_d", "answer": "correct_ans"
    })
    
    final_cols = ["section", "topic", "difficulty", "question", "option_a", "option_b", "option_c", "option_d", "correct_ans"]
    
    output_path = get_path("seed_quiz_questions.csv")
    df[final_cols].to_csv(output_path, index=False, encoding='utf-8')
    print(f"Successfully processed {len(df)} quiz questions into {output_path}\n")


def refine_interview_questions():
    print("--- 2. Refining Question Bank (Open-ended) Data ---")
    dataframes = []

    # 1. Software Questions
    path_sw = get_path("Software Questions.csv")
    if os.path.exists(path_sw):
        df_sw = safe_read_file(path_sw)
        print(f"   -> Found {len(df_sw)} rows.")
        df_sw = standardize_columns(df_sw, {
            "title": ["Question"],
            "body": ["Answer"],
            "category": ["Category"],
            "difficulty": ["Difficulty"]
        }, default_role="Software Engineer")
        dataframes.append(df_sw)
    else:
        print("Skipping: 'Software Questions.csv' not found.")

    # 2. Data Science Concepts
    path_ds = get_path("1170_data_science_concepts.csv")
    if os.path.exists(path_ds):
        df_ds = safe_read_file(path_ds)
        print(f"   -> Found {len(df_ds)} rows.")
        df_ds = standardize_columns(df_ds, {
            "title": ["Question"],
            "body": ["Answer"]
        }, default_role="Data Scientist")
        dataframes.append(df_ds)
    else:
        print("Skipping: '1170_data_science_concepts.csv' not found.")

    # 3. Interview Questions (Large File - CSV or Excel AUTO DETECTED)
    path_excel = find_large_interview_file()
    if path_excel and os.path.exists(path_excel):
        df_excel = safe_read_file(path_excel)
        print(f"Target Found: '{os.path.basename(path_excel)}' -> Loaded {len(df_excel)} rows!")
        df_excel = standardize_columns(df_excel, {
            "title": ["Question"],
            "body": ["Expected Answer", "Answer"],
            "category": ["Category"],
            "difficulty": ["Level", "Difficulty"]
        }, default_role="Software Engineer")
        dataframes.append(df_excel)
    else:
        print("Skipping: Your large Interview Questions file could not be detected.")

    # 4. Coding Interview Question Bank
    path_bank = get_path("coding_interview_question_bank.csv")
    if os.path.exists(path_bank):
        df_bank = safe_read_file(path_bank)
        print(f"   -> Found {len(df_bank)} rows.")
        df_bank = standardize_columns(df_bank, {
            "title": ["question"],
            "category": ["category"],
            "difficulty": ["difficulty"]
        }, default_role="Software Engineer")
        df_bank['body'] = "No answer provided." 
        dataframes.append(df_bank[['title', 'body', 'role', 'category', 'difficulty']])
    else:
        print("Skipping: 'coding_interview_question_bank.csv' not found.")

    # 5. Full Interview Questions Dataset
    path_full = get_path("full_interview_questions_dataset.csv")
    if os.path.exists(path_full):
        df_full = safe_read_file(path_full)
        print(f"   -> Found {len(df_full)} rows.")
        df_full = standardize_columns(df_full, {
            "title": ["question"],
            "category": ["category"],
            "difficulty": ["difficulty"],
            "role": ["role"]
        })
        df_full['body'] = "No answer provided." 
        dataframes.append(df_full[['title', 'body', 'role', 'category', 'difficulty']])
    else:
        print("Skipping: 'full_interview_questions_dataset.csv' not found.")

    if not dataframes:
        print("\nError: No open-ended interview data files were found inside the 'csv' folder!")
        return

    print("\nMerging datasets and standardizing formatting...")
    master_df = pd.concat(dataframes, ignore_index=True)
    
    initial_count = len(master_df)
    master_df = master_df.dropna(subset=['title'])
    dropped_count = initial_count - len(master_df)
    if dropped_count > 0:
        print(f"Cleaned up {dropped_count} rows with missing question titles.")
    
    master_df['source'] = 'curated' 
    master_df['difficulty'] = master_df['difficulty'].fillna('Medium').astype(str).str.strip().str.capitalize()
    master_df['role'] = master_df['role'].fillna('General').astype(str).str.strip().str.title()
    
    # Strip whitespace from existing category entries, keep blank/None safe
    master_df['category'] = master_df['category'].fillna('Technical').astype(str).str.strip()

    output_path = get_path("seed_interview_questions.csv")
    master_df.to_csv(output_path, index=False, encoding='utf-8')
    print(f"Master File Saved: {output_path} now has a total of {len(master_df)} pristine questions!\n")

if __name__ == "__main__":
    refine_quiz_questions()
    refine_interview_questions()