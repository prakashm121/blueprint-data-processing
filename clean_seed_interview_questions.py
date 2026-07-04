import pandas as pd
import os

CSV_DIR = "csv"

def get_path(filename):
    return os.path.join(CSV_DIR, filename)


def clean_data():
    input_file = get_path('seed_interview_questions.csv')

    if not os.path.exists(input_file):
        print(f"❌  {input_file} not found. Run refine_quiz_and_interview_questions.py first.")
        return

    print("Loading master dataset for final cleaning...")
    df = pd.read_csv(input_file)

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 1 — Ensure 'skill' column exists and is clean
    # We do this first because we need the skill to properly categorize
    # UI/UX and Data Analytics tools.
    # ─────────────────────────────────────────────────────────────────────────
    if 'skill' not in df.columns:
        df['skill'] = ''
    df['skill'] = df['skill'].fillna('').astype(str).str.strip()

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 2 — Normalize initial categories
    # ─────────────────────────────────────────────────────────────────────────
    CATEGORY_NORMALIZE = {
        'AI & Machine Learning':   'AI & ML',
        'Data Science & AI':       'AI & ML',
        'Machine Learning':        'AI & ML',
        'Deep Learning':           'AI & ML',
        'Data Science':            'AI & ML',
        'Artificial Intelligence': 'AI & ML',
        'Data Engineering & BI':   'AI & ML',
        'Data Engineering':        'AI & ML',
        'Back-end':          'Backend',
        'Web Development':   'Backend',
        'Web & API':         'Backend',
        'Full-stack':        'Backend',
        'Distributed Systems': 'Backend',
        'Front-end': 'Frontend',
        'UI/UX':     'UI/UX & Design', # Direct map if it exists
        'Devops':          'DevOps',
        'Version Control': 'DevOps',
        'Tools & Ecosystem': 'DevOps',
        'Database and SQL':  'Database',
        'Database Systems':  'Database',
        'Security':          'Security & Networking',
        'Cyber Security':    'Security & Networking',
        'Networking':        'Security & Networking',
        'Data Structures': 'DSA',
        'Algorithms':      'DSA',
        'General Programming':      'Programming Languages',
        'General Program':          'Programming Languages',
        'Languages and Frameworks': 'Programming Languages',
        'Low-level Systems':        'Programming Languages',
        'Software Testing': 'Testing & QA',
        'Core Mandatory': 'Core Subjects',
    }

    df['category'] = df['category'].map(lambda x: CATEGORY_NORMALIZE.get(x, x))

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 3 — Split 'Technical' into specific Data BI & UI/UX categories
    # ─────────────────────────────────────────────────────────────────────────
    BI_SKILLS = {"Tableau", "Power BI", "Looker", "QlikView"}
    UI_SKILLS = {"Figma", "Sketch", "Adobe XD", "InVision", "Axure RP", "Balsamiq", "Adobe Photoshop", "Adobe Creative Suite", "Adobe Illustrator", "Proto.io"}

    def fix_technical_categories(row):
        cat = row['category']
        skill = row['skill']
        if cat == 'Technical':
            if skill in BI_SKILLS:
                return 'Data Analytics & BI'
            if skill in UI_SKILLS:
                return 'UI/UX & Design'
        return cat

    df['category'] = df.apply(fix_technical_categories, axis=1)

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 4 — Assign roles per category (Synced perfectly with JSON)
    # ─────────────────────────────────────────────────────────────────────────
    CATEGORY_TO_ROLES = {
        'Programming Languages':  ['Backend Engineer', 'Full Stack Engineer', 'Software Engineer', 'Frontend Engineer'],
        'Backend':                ['Backend Engineer', 'Full Stack Engineer', 'Software Engineer'],
        'Frontend':               ['Full Stack Engineer', 'Frontend Engineer'],
        'Database':               ['Backend Engineer', 'Full Stack Engineer', 'Software Engineer', 'Data Engineer'],
        'AI & ML':                ['Data Scientist', 'ML Engineer', 'Data Engineer'],
        'DSA':                    ['Backend Engineer', 'Full Stack Engineer', 'Software Engineer', 'Frontend Engineer', 'ML Engineer'],
        'System Design':          ['Backend Engineer', 'Full Stack Engineer', 'Software Engineer'],
        'Security & Networking':  ['DevOps Engineer', 'Software Engineer', 'Security Engineer'],
        'DevOps':                 ['DevOps Engineer', 'Software Engineer'],
        'Cloud':                  ['DevOps Engineer', 'Backend Engineer', 'Software Engineer'], 
        'Testing & QA':           ['QA Engineer', 'Software Engineer'],
        'Emerging Tech':          ['Full Stack Engineer', 'Software Engineer', 'ML Engineer'],
        'Blockchain':             ['Full Stack Engineer', 'Software Engineer'],
        'Core Subjects':          ['Backend Engineer', 'Full Stack Engineer', 'Software Engineer', 'Frontend Engineer'],
        'Data Analytics & BI':    ['Data Scientist', 'Data Engineer'],
        'UI/UX & Design':         ['Full Stack Engineer', 'Frontend Engineer', 'UI/UX Designer'],
        'Technical':              ['Data Scientist', 'ML Engineer'], # Fallback for remaining true technicals
        'Behavioral':             ['HR'],
        'General':                ['Software Engineer'],
    }

    ORIGINAL_ROLE_MAP = {
        'Software Engineer': None, 
        'Data Scientist':    ['Data Scientist', 'ML Engineer'],
        'Hr':                ['HR'],
    }

    def assign_roles(row):
        orig_role = row.get('role', '')
        override  = ORIGINAL_ROLE_MAP.get(orig_role)
        if override:
            return override
        cat = row['category']
        return CATEGORY_TO_ROLES.get(cat, ['Software Engineer'])

    df['roles'] = df.apply(assign_roles, axis=1)

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 5 — Normalize difficulty
    # ─────────────────────────────────────────────────────────────────────────
    df['difficulty'] = (
        df['difficulty']
        .replace('Difficult', 'Hard')
        .astype(str)
        .str.strip()
        .str.capitalize()
    )

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 6 — Drop old role column; reorder columns
    # ─────────────────────────────────────────────────────────────────────────
    cols_to_drop = [c for c in ['role'] if c in df.columns]
    df = df.drop(columns=cols_to_drop)

    if 'source' not in df.columns:
        df['source'] = 'curated'

    df = df[['title', 'body', 'category', 'skill', 'difficulty', 'roles', 'source']]

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 7 — Deduplicate on title (case-insensitive)
    # ─────────────────────────────────────────────────────────────────────────
    before = len(df)
    df['_title_key'] = df['title'].astype(str).str.lower().str.strip()
    df = df.drop_duplicates(subset=['_title_key'])
    df = df.drop(columns=['_title_key'])
    after = len(df)

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 8 — Print stats and save
    # ─────────────────────────────────────────────────────────────────────────
    print(f"\nDeduplication: removed {before - after} duplicate titles")
    print(f"Final row count: {after}\n")

    print("Category breakdown:")
    print(df['category'].value_counts().to_string())
    print()

    print("Difficulty breakdown:")
    print(df['difficulty'].value_counts().to_string())
    print()

    print("Top 20 skills:")
    print(df[df['skill'] != '']['skill'].value_counts().head(20).to_string())
    print()

    print("Sample UI/UX & Design rows:")
    ui_sample = df[df['category'] == 'UI/UX & Design'][['title', 'skill', 'roles']].head(3)
    if len(ui_sample):
        print(ui_sample.to_string())
    else:
        print("  ⚠️  No UI/UX & Design rows found")

    output_path = get_path('seed_interview_questions_clean.csv')
    df.to_csv(output_path, index=False, encoding='utf-8')
    print(f"\n✅ Saved → {output_path}")


if __name__ == "__main__":
    clean_data()