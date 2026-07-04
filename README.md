# Blueprint Data Engineering & Ingestion Pipeline

This repository contains the data ingestion and preprocessing pipeline used to prepare the technical interview question dataset for **Blueprint**.

The pipeline reads question banks collected from multiple sources, cleans and standardizes the data, removes invalid and duplicate records, normalizes categories, and generates production-ready seed files for the application database.

---

# About Blueprint

Blueprint is an AI-powered career planning platform that helps students prepare for technical interviews through personalized learning roadmaps, AI mentorship, and mock interviews.

The interview module requires a large, consistent, and searchable question bank. This repository contains the preprocessing pipeline used to build that dataset before it is imported into the production database.

---

# Features

The pipeline performs the following tasks:

- Reads data from both Excel (`.xlsx`, `.xls`) and CSV files.
- Handles different text encodings with automatic fallback when required.
- Maps different column names from multiple datasets into a common schema.
- Removes incomplete or invalid records.
- Normalizes categories into a consistent taxonomy.
- Maps each question to one or more applicable engineering roles.
- Removes duplicate questions using normalized text comparison.
- Exports clean seed files ready for database import.

---

# Pipeline Structure

```text
blueprint-data-processing/
├── README.md
├── clean_seed_interview_questions.py
├── companywise_leetcode_refiner.py
├── refine_quiz_and_interview_questions.py
├── csv/
│   ├── 1170_data_science_concepts.csv
│   ├── coding_interview_question_bank.csv
│   ├── full_interview_questions_dataset.csv
│   ├── Interview_Questions.xlsx
│   ├── Leetcode interview questions companywise.csv
│   ├── leetcode.csv
│   ├── leetcode_question_details.csv
│   ├── leetcode_questions.csv
│   ├── Placement_Interview_Quiz_Questions.csv
│   ├── seed_interview_questions.csv
│   ├── seed_interview_questions_clean.csv
│   ├── seed_quiz_questions.csv
│   ├── Software Questions.csv
│   └── ultimate_master_coding_questions.csv
├── outputimages/
│   ├── finalcleaningoutput1.png
│   ├── InterviewQuestionsoutput.png
│   └── LeetcodeOutput.png
└── venv/
```

---

# Processing Flow

## Stage 1 — Data Extraction and Standardization

**Script**

```
refine_quiz_and_interview_questions.py
```

Responsibilities:

- Load all supported datasets
- Detect file format automatically
- Handle different text encodings
- Standardize column names
- Remove records missing required fields
- Merge all sources into a single intermediate dataset

Output:

```
seed_interview_questions.csv
```

---

## Stage 2 — Data Cleaning and Normalization

**Script**

```
clean_seed_interview_questions.py
```

Responsibilities:

- Normalize category names
- Map questions to engineering roles
- Clean whitespace and text formatting
- Remove duplicate questions
- Generate the final production seed dataset

Output:

```
seed_interview_questions_clean.csv
```

---

# Category Normalization

Different datasets often use different names for the same topic.

For example,

```
Machine Learning
Artificial Intelligence
Deep Learning
Data Science & AI
```

are normalized to

```
AI & ML
```

This keeps the final dataset consistent and simplifies filtering inside the application.

---

# Role Mapping

Each question is mapped to one or more engineering roles based on its category.

For example,

```
Database
```

becomes

```
[
  "Software Engineer",
  "Backend Engineer",
  "Full Stack Engineer",
  "Data Engineer"
]
```

This allows the application to reuse the same question across multiple interview tracks.

---

# Deduplication

Duplicate questions are removed after normalizing the text by:

- converting to lowercase
- trimming leading and trailing whitespace
- comparing normalized titles

This avoids duplicate records caused only by formatting differences.

---

# Dataset Statistics

| Metric | Value |
|---------|------:|
| Total records processed | 34,712 |
| Duplicate records removed | 733 |
| Final interview questions | 33,979 |

---

# Category Distribution

| Category | Questions |
|----------|----------:|
| AI & ML | 6,713 |
| Programming Languages | 6,010 |
| Frontend | 5,810 |
| Backend | 3,550 |
| Database | 2,297 |
| Security & Networking | 2,153 |
| Emerging Tech | 2,098 |
| DevOps | 2,056 |
| Technical (General) | 1,769 |
| Other Technical Core | 1,523 |

---

# Difficulty Distribution

| Difficulty | Questions |
|------------|----------:|
| Medium | 12,127 |
| Hard | 11,057 |
| Easy | 10,795 |

---

# Technologies

- Python
- Pandas
- OpenPyXL

---

# Running the Pipeline

Install the required packages.

```bash
pip install pandas openpyxl
```

Run the extraction stage.

```bash
python refine_quiz_and_interview_questions.py
```

Run the cleaning stage.

```bash
python clean_seed_interview_questions.py
```

The final dataset will be generated as:

```
csv/seed_interview_questions_clean.csv
```

---

# Output Images

The repository includes the following generated visual outputs in the outputimages folder:
![LeetCode output](outputimages/LeetcodeOutput.png)

![Interview questions output](outputimages/InterviewQuestionsoutput.png)

![Final cleaning output](outputimages/finalcleaningoutput1.png)

![Final cleaning output](outputimages/finalcleaningoutput2.png)
