import pandas as pd
import os

CSV_DIR = "csv"

def get_path(filename):
    return os.path.join(CSV_DIR, filename)

def clean_data():
    input_file = get_path('seed_interview_questions.csv')
    
    if not os.path.exists(input_file):
        print(f"❌ Error: Could not find {input_file}. Make sure you run the first script to generate it!")
        return

    print("Loading master dataset for final cleaning...")
    df = pd.read_csv(input_file)

    # ─────────────────────────────────────────────────────────────
    # STEP 1 — Normalize categories (collapse duplicates/variants)
    # ─────────────────────────────────────────────────────────────
    CATEGORY_NORMALIZE = {
        # AI / ML cluster
        'AI & Machine Learning':  'AI & ML',
        'Data Science & AI':      'AI & ML',
        'Machine Learning':       'AI & ML',
        'Deep Learning':          'AI & ML',
        'Data Science':           'AI & ML',
        'Artificial Intelligence':'AI & ML',
        'Data Engineering & BI':  'AI & ML',
        'Data Engineering':       'AI & ML',
        # Backend cluster
        'Back-end':               'Backend',
        'Web Development':        'Backend',
        'Web & API':              'Backend',
        'Full-stack':             'Backend',
        'Distributed Systems':    'Backend',
        # Frontend cluster
        'Front-end':              'Frontend',
        'UI/UX':                  'Frontend',
        # DevOps cluster
        'DevOps':                 'DevOps',
        'Devops':                 'DevOps',
        'Version Control':        'DevOps',
        'Tools & Ecosystem':      'DevOps',
        'Cloud':                  'DevOps',
        # Database cluster
        'Database and SQL':       'Database',
        'Database Systems':       'Database',
        # Security cluster
        'Security':               'Security & Networking',
        'Cyber Security':         'Security & Networking',
        'Networking':             'Security & Networking',
        # DSA cluster
        'Data Structures':        'DSA',
        'Algorithms':             'DSA',
        # Languages cluster
        'General Programming':    'Programming Languages',
        'General Program':        'Programming Languages',
        'Languages and Frameworks':'Programming Languages',
        'Low-level Systems':      'Programming Languages',
        # Testing
        'Software Testing':       'Testing & QA',
        # Core subjects
        'Core Mandatory':         'Core Subjects',
        # Behavioral
        'Behavioral':             'Behavioral',
        # Technical (Data Scientist role)
        'Technical':              'Technical',
    }
    
    df['category'] = df['category'].map(lambda x: CATEGORY_NORMALIZE.get(x, x))

    # ─────────────────────────────────────────────────────────────
    # STEP 2 — Define role mapping per category
    # ─────────────────────────────────────────────────────────────
    CATEGORY_TO_ROLES = {
        'Programming Languages':  ['Software Engineer', 'Backend Engineer', 'Frontend Engineer', 'Full Stack Engineer'],
        'Backend':                ['Software Engineer', 'Backend Engineer', 'Full Stack Engineer'],
        'Frontend':               ['Frontend Engineer', 'Full Stack Engineer'],
        'Database':               ['Software Engineer', 'Backend Engineer', 'Full Stack Engineer', 'Data Engineer'],
        'AI & ML':                ['Data Scientist', 'ML Engineer', 'Data Engineer'],
        'DSA':                    ['Software Engineer', 'Backend Engineer', 'Frontend Engineer', 'Full Stack Engineer', 'ML Engineer'],
        'System Design':          ['Software Engineer', 'Backend Engineer', 'Full Stack Engineer'],
        'Security & Networking':  ['Software Engineer', 'Security Engineer', 'DevOps Engineer'],
        'DevOps':                 ['DevOps Engineer', 'Software Engineer'],
        'Testing & QA':           ['QA Engineer', 'Software Engineer'],
        'Emerging Tech':          ['Software Engineer', 'Full Stack Engineer', 'ML Engineer'],
        'Blockchain':             ['Software Engineer', 'Full Stack Engineer'],
        'Cloud':                  ['DevOps Engineer', 'Backend Engineer'],
        'Core Subjects':          ['Software Engineer', 'Backend Engineer', 'Frontend Engineer', 'Full Stack Engineer'],
        'Technical':              ['Data Scientist', 'ML Engineer'],
        'Behavioral':             ['HR'],
        'General':                ['Software Engineer'],
    }

    # Override role from original column where it was already specific
    ORIGINAL_ROLE_MAP = {
        'Software Engineer': None,   # use category-based mapping
        'Data Scientist':    ['Data Scientist', 'ML Engineer'],
        'Hr':                ['HR'],
    }

    def assign_roles(row):
        orig_role = row['role']
        override = ORIGINAL_ROLE_MAP.get(orig_role)
        if override:
            return override
        # use category-based fallback
        cat = row['category']
        return CATEGORY_TO_ROLES.get(cat, ['Software Engineer'])

    df['roles'] = df.apply(assign_roles, axis=1)

    # ─────────────────────────────────────────────────────────────
    # STEP 3 — Normalize difficulty
    # ─────────────────────────────────────────────────────────────
    df['difficulty'] = df['difficulty'].replace('Difficult', 'Hard')
    df['difficulty'] = df['difficulty'].astype(str).str.capitalize()

    # ─────────────────────────────────────────────────────────────
    # STEP 4 — Drop old role column, reorder
    # ─────────────────────────────────────────────────────────────
    df = df.drop(columns=['role'])
    # Ensure source column exists
    if 'source' not in df.columns:
        df['source'] = 'curated'
        
    df = df[['title', 'body', 'category', 'difficulty', 'roles', 'source']]

    # ─────────────────────────────────────────────────────────────
    # STEP 5 — Final dedup on title
    # ─────────────────────────────────────────────────────────────
    before = len(df)
    df['title_lower'] = df['title'].astype(str).str.lower().str.strip()
    df = df.drop_duplicates(subset=['title_lower'])
    df = df.drop(columns=['title_lower'])
    after = len(df)

    # ─────────────────────────────────────────────────────────────
    # STEP 6 — Print Stats and Save
    # ─────────────────────────────────────────────────────────────
    print(f"Removed {before - after} duplicate titles")
    print(f"Final row count: {after}\n")
    
    print("Category breakdown:")
    print(df['category'].value_counts().to_string(), "\n")
    
    print("Difficulty breakdown:")
    print(df['difficulty'].value_counts().to_string(), "\n")
    
    print("Sample rows:")
    print(df.head(5)[['title','category','difficulty','roles']].to_string())

    output_path = get_path('seed_interview_questions_clean.csv')
    df.to_csv(output_path, index=False, encoding='utf-8')
    print(f"\n✅ Saved clean dataset to {output_path}")

if __name__ == "__main__":
    clean_data()