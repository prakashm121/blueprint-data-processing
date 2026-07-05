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
    # ─────────────────────────────────────────────────────────────────────────
    if 'skill' not in df.columns:
        df['skill'] = ''
    df['skill'] = df['skill'].fillna('').astype(str).str.strip()

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 2 — Fill missing body answers
    # ─────────────────────────────────────────────────────────────────────────
    df['body'] = df['body'].fillna('No answer provided.')
    df['body'] = df['body'].replace('', 'No answer provided.')

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 3 — Catch-all category normalisation
    # The refine script already runs map_category(), so most values will
    # already be clean.  This step handles any edge-cases or residual raw
    # strings that slip through (e.g. from new source files added later).
    # ─────────────────────────────────────────────────────────────────────────
    CATEGORY_NORMALIZE = {
        # AI & ML
        'AI & Machine Learning':    'AI & ML',
        'Data Science & AI':        'AI & ML',
        'Machine Learning':         'AI & ML',
        'Deep Learning':            'AI & ML',
        'Data Science':             'AI & ML',
        'Artificial Intelligence':  'AI & ML',
        'Data Engineering & BI':    'AI & ML',
        'Data Engineering':         'AI & ML',
        # Backend
        'Back-end':                 'Backend',
        'Back End':                 'Backend',
        'Web Development':          'Backend',
        'Web & API':                'Backend',
        'Full-stack':               'Backend',
        'Full Stack':               'Backend',
        'Distributed Systems':      'Backend',
        # Frontend
        'Front-end':                'Frontend',
        'Front End':                'Frontend',
        # UI/UX & Design
        'UI/UX':                    'UI/UX & Design',
        'UX':                       'UI/UX & Design',
        'Design':                   'UI/UX & Design',
        # DevOps
        'Devops':                   'DevOps',
        'Version Control':          'DevOps',
        'Tools & Ecosystem':        'DevOps',
        # Database
        'Database and SQL':         'Database',
        'Database Systems':         'Database',
        # Security & Networking
        'Security':                 'Security & Networking',
        'Cyber Security':           'Security & Networking',
        'Networking':               'Security & Networking',
        # DSA
        'Data Structures':          'DSA',
        'Algorithms':               'DSA',
        # Programming Languages
        'General Programming':      'Programming Languages',
        'General Program':          'Programming Languages',
        'Languages and Frameworks': 'Programming Languages',
        'Low-level Systems':        'Programming Languages',
        # Testing & QA
        'Software Testing':         'Testing & QA',
        # Core Subjects
        'Core Mandatory':           'Core Subjects',
        'Operating Systems':        'Core Subjects',
        # System Design variants
        'Systems Design':           'System Design',
        # Emerging Tech
        'Emerging Technology':      'Emerging Tech',
    }

    df['category'] = df['category'].map(lambda x: CATEGORY_NORMALIZE.get(x, x))

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 4 — Reclassify any remaining 'Technical' rows using skill + title
    # 'Technical' should never appear in the final output.
    # ─────────────────────────────────────────────────────────────────────────

    # Skill → category (covers every skill seen in Technical rows)
    SKILL_TO_CATEGORY = {
        # Core CS
        'OOP':                  'Core Subjects',
        'DSA':                  'DSA',
        'Operating Systems':    'Core Subjects',
        # Build / version-control tools → DevOps
        'Git':                  'DevOps',
        'GitHub':               'DevOps',
        'GitLab':               'DevOps',
        'Bitbucket':            'DevOps',
        'Gradle':               'DevOps',
        'Maven':                'DevOps',
        'Ant':                  'DevOps',
        'Yarn':                 'DevOps',
        'pip':                  'DevOps',
        'Composer':             'DevOps',
        'IntelliJ':             'DevOps',
        'PyCharm':              'DevOps',
        'Jetty':                'DevOps',
        # API / web layer → Backend
        'REST API':             'Backend',
        'gRPC':                 'Backend',
        'GraphQL':              'Backend',
        'SOAP':                 'Backend',
        'WebSockets':           'Backend',
        'Nginx':                'Backend',
        # Cloud → DevOps
        'AWS':                  'DevOps',
        'GCP':                  'DevOps',
        'Azure':                'DevOps',
        'IBM Cloud':            'DevOps',
        'Heroku':               'DevOps',
        'DigitalOcean':         'DevOps',
        'Oracle Cloud':         'DevOps',
        'OpenStack':            'DevOps',
        'VMware vSphere':       'DevOps',
        # BI tools → Data Analytics & BI
        'Tableau':              'Data Analytics & BI',
        'Power BI':             'Data Analytics & BI',
        'Looker':               'Data Analytics & BI',
        'QlikView':             'Data Analytics & BI',
        # UI/UX tools
        'Figma':                'UI/UX & Design',
        'Sketch':               'UI/UX & Design',
        'Adobe XD':             'UI/UX & Design',
        'InVision':             'UI/UX & Design',
        'Axure RP':             'UI/UX & Design',
        'Balsamiq':             'UI/UX & Design',
        'Adobe Photoshop':      'UI/UX & Design',
        'Adobe Creative Suite': 'UI/UX & Design',
        'Adobe Illustrator':    'UI/UX & Design',
        'Proto.io':             'UI/UX & Design',
    }

    # Title keywords for empty-skill Technical rows
    DSA_KEYWORDS = [
        'list', 'tuple', 'array', 'hashmap', 'hash map', 'stack', 'queue',
        'tree', 'graph', 'linked list', 'binary', 'merge sort', 'quick sort',
        'recursion', 'big o', 'algorithm', 'pointer', 'dictionary',
        'inheritance', 'encapsulation', 'polymorphism', 'abstraction',
        'interface', 'generics', 'lambda',
    ]
    CORE_KEYWORDS = [
        'oop', 'object-oriented', 'deadlock', 'multithreading', 'concurrency',
        'garbage collection', 'virtual memory', 'process', 'thread',
        'semaphore', 'mutex', 'operating system', 'exception handling',
        'memory management',
    ]
    BACKEND_KEYWORDS = [
        'rest api', 'grpc', 'graphql', 'soap', 'websocket', 'nginx',
        'microservice', 'load balanc', 'reverse proxy', 'message broker',
        'sql injection', 'authentication', 'oauth',
    ]
    SYSTEM_DESIGN_KEYWORDS = [
        'system design', 'scalab', 'cap theorem', 'cdn', 'caching',
        'fault toleran', 'high availab', 'sharding', 'replication',
    ]

    def reclassify_technical(row):
        if row['category'] != 'Technical':
            return row['category']

        skill = row['skill']

        # 1. Skill-based remap (most precise)
        if skill and skill in SKILL_TO_CATEGORY:
            return SKILL_TO_CATEGORY[skill]

        # 2. Title-keyword remap for empty / unrecognised skill rows
        title = str(row['title']).lower()

        if any(kw in title for kw in SYSTEM_DESIGN_KEYWORDS):
            return 'System Design'
        if any(kw in title for kw in DSA_KEYWORDS):
            return 'DSA'
        if any(kw in title for kw in CORE_KEYWORDS):
            return 'Core Subjects'
        if any(kw in title for kw in BACKEND_KEYWORDS):
            return 'Backend'

        # 3. Truly ambiguous → Core Subjects (better than leaving as Technical)
        return 'Core Subjects'

    df['category'] = df.apply(reclassify_technical, axis=1)

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 5 — Assign roles per category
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
        'Behavioral':             ['HR'],
        'General':                ['Software Engineer'],
    }

    # Only override role when the source explicitly tagged a non-standard role
    ROLE_OVERRIDES = {
        'Data Scientist': ['Data Scientist', 'ML Engineer'],
        'Hr':             ['HR'],
    }

    def assign_roles(row):
        override = ROLE_OVERRIDES.get(row.get('role', ''))
        if override:
            return override
        return CATEGORY_TO_ROLES.get(row['category'], ['Software Engineer'])

    df['roles'] = df.apply(assign_roles, axis=1)

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 6 — Normalize difficulty
    # ─────────────────────────────────────────────────────────────────────────
    df['difficulty'] = (
        df['difficulty']
        .replace('Difficult', 'Hard')
        .astype(str)
        .str.strip()
        .str.capitalize()
    )

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 7 — Drop old role column, ensure source, reorder columns
    # ─────────────────────────────────────────────────────────────────────────
    df = df.drop(columns=[c for c in ['role'] if c in df.columns])

    if 'source' not in df.columns:
        df['source'] = 'curated'

    df = df[['title', 'body', 'category', 'skill', 'difficulty', 'roles', 'source']]

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 8 — Deduplicate on title (case-insensitive)
    # ─────────────────────────────────────────────────────────────────────────
    before = len(df)
    df['_title_key'] = df['title'].astype(str).str.lower().str.strip()
    df = df.drop_duplicates(subset=['_title_key'])
    df = df.drop(columns=['_title_key'])
    after = len(df)

    # ─────────────────────────────────────────────────────────────────────────
    # STEP 9 — Stats and save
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

    # Spot-check key categories
    for cat in ['System Design', 'Core Subjects', 'DSA', 'DevOps',
                 'UI/UX & Design', 'Data Analytics & BI', 'Behavioral']:
        count = len(df[df['category'] == cat])
        sample = df[df['category'] == cat][['title', 'skill', 'roles']].head(2)
        print(f"'{cat}' ({count} rows):")
        if count:
            print(sample.to_string())
        else:
            print(f"  ⚠️  No rows found for '{cat}'")
        print()

    # Warn if any Technical rows slipped through
    tech_remaining = len(df[df['category'] == 'Technical'])
    if tech_remaining:
        print(f"⚠️  WARNING: {tech_remaining} rows still have category='Technical'. "
              f"Add their skills/title patterns to SKILL_TO_CATEGORY or keyword lists.")
    else:
        print("✅ No 'Technical' rows remaining — all categories resolved.")

    output_path = get_path('seed_interview_questions_clean.csv')
    df.to_csv(output_path, index=False, encoding='utf-8')
    print(f"\n✅ Saved → {output_path}")


if __name__ == "__main__":
    clean_data()