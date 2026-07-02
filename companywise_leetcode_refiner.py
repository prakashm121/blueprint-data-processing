import pandas as pd
import re
import os

CSV_DIR = "csv"

def get_path(filename):
    return os.path.join(CSV_DIR, filename)

def clean_title(title):
    if pd.isna(title):
        return title
    # Removes the leading numbers and dot, e.g., "1. Two Sum" -> "Two Sum"
    return re.sub(r'^\d+\.\s*', '', str(title)).strip()

def merge_all_leetcode_data():
    print("--- Merging LeetCode Data + Company Info ---")
    
    req_files = [
        "leetcode_questions.csv", 
        "leetcode_question_details.csv", 
        "leetcode.csv", 
        "Leetcode interview questions companywise.csv"
    ]
    
    # Verify all files exist in the csv folder
    for f in req_files:
        if not os.path.exists(get_path(f)):
            print(f"Missing required file: {get_path(f)}. Cannot proceed.")
            return

    # 1. Load all files
    df_questions = pd.read_csv(get_path("leetcode_questions.csv"))
    df_details = pd.read_csv(get_path("leetcode_question_details.csv"))
    df_leetcode = pd.read_csv(get_path("leetcode.csv"))
    df_company = pd.read_csv(get_path("Leetcode interview questions companywise.csv"))

    print("Cleaning and structuring data...")
    df_leetcode['clean_title'] = df_leetcode['title'].apply(clean_title)

    # 2. Group companies for each question
    grouped_companies = df_company.groupby('Title')['company'].apply(
        lambda x: ', '.join(x.dropna().unique())
    ).reset_index()
    grouped_companies.rename(columns={'Title': 'title', 'company': 'companies'}, inplace=True)

    # 3. Merge base questions and their HTML details
    merged_1 = pd.merge(df_questions, df_details, on='title', how='inner', suffixes=('_q', '_det'))

    # 4. Merge with the leetcode.csv metadata
    master_df = pd.merge(merged_1, df_leetcode, left_on='title', right_on='clean_title', how='left')
    master_df = master_df.rename(columns={'title_x': 'title'})

    # 5. Merge in the company data
    final_master = pd.merge(master_df, grouped_companies, on='title', how='left')

    # 6. Explicitly select the columns to keep
    cols_to_keep = [
        'questionFrontendId', 
        'title', 
        'titleSlug', 
        'difficulty_q', 
        'content', 
        'topicTags', 
        'codeSnippets',     
        'acRate',
        'companies',         
        'problem_URL',
        'is_premium'
    ]
    
    master_clean = final_master[cols_to_keep].copy()
    
    # 7. Rename exactly to what your SQLAlchemy model expects
    master_clean.rename(columns={
        'difficulty_q': 'difficulty', 
        'questionFrontendId': 'frontend_id',
        'topicTags': 'topic_tags',
        'codeSnippets': 'code_snippets'
    }, inplace=True)

    # Drop potential duplicates
    master_clean.drop_duplicates(subset=['frontend_id'], inplace=True)

    # 8. Save the final ultimate file into the csv folder
    output_path = get_path("ultimate_master_coding_questions.csv")
    master_clean.to_csv(output_path, index=False)
    
    print(f"✅ Successfully created {output_path} with {len(master_clean)} questions.")
    
    companies_count = master_clean['companies'].notna().sum()
    print(f"✅ Questions with Company Tags: {companies_count} / {len(master_clean)}")
    snippets_count = master_clean['code_snippets'].notna().sum()
    print(f"✅ Questions containing valid Code Snippets: {snippets_count} / {len(master_clean)}\n")

if __name__ == "__main__":
    merge_all_leetcode_data()