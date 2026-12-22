# Portfolio Match

Turn a job posting into a short, evidence-backed email. Designed for a student to demonstrate retrieval-augmented generation (RAG) in a technical interview.

## Problem and objectives

Applicants often reuse the same projects for every role. A language model can also mistake an employer's wish list for the applicant's skills. This app separates those sources, ranks relevant work from [Sagar's public portfolio](https://github.com/sagaruradi), and creates a draft for human review.

## Features and architecture

- Inspect the extracted role, skills, experience and responsibilities as JSON.
- See up to two projects with cosine similarities and repository links.
- Generate a draft below 150 words, including subject and signature. Copy from the code block or download plain text. Nothing is sent to an employer.
- A weak match produces an interest-only inquiry without project claims.

```mermaid
flowchart TD
  A[Reviewed GitHub snapshot] --> B[CSV via Pandas]
  B --> C[Local MiniLM] --> D[(Persistent ChromaDB)]
  E[Streamlit posting] --> F[Groq extraction via LangChain]
  F --> G[Validated job JSON]
  G --> H[MiniLM query] --> D
  D --> I[Filter top two]
  I --> J[Approved contribution sentences]
  J --> K[Groq email drafting]
  G --> K
  N[Candidate name] --> K
  K --> L[Python adds evidence and links and checks length]
  I --> L
  L --> M[Review and download]
```

Python 3.12 runs Streamlit, Pandas and ChromaDB. Chroma uses the ONNX version of the Sentence Transformers all-MiniLM-L6-v2 model. LangChain's ChatGroq integration sends two chat requests. Pydantic validates JSON, python-dotenv reads configuration and Pytest exercises the pipeline.

## Run locally

Install Python 3.12 and run these commands in PowerShell.

```powershell
git clone https://github.com/sagaruradi/portfolio-match.git
cd portfolio-match
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

If using uv instead, run `uv venv --python 3.12 .venv` and `uv pip install -r requirements.txt`. On macOS/Linux use `python3.12 -m venv .venv` and replace the Windows executable path with `.venv/bin/python`.

1. Create a [Groq key](https://console.groq.com/keys). Run `Copy-Item .env.example .env` once if you do not already have a .env file. Set `GROQ_API_KEY` in that local file. Keep the key private.
2. Set `GROQ_MODEL=llama-3.3-70b-versatile` for eligible enterprise accounts. Groq [ended free and developer access to these Llama models on August 16, 2026](https://console.groq.com/docs/deprecations). The example selects `openai/gpt-oss-20b` for students. With no model variable the code selects Llama. Check [current model access](https://console.groq.com/docs/models) and restart after changes.
3. Run the following commands. The first command also works without a Groq key.

```powershell
.\.venv\Scripts\python.exe portfolio.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [localhost](http://localhost:8501), enter your name, paste the posting and submit. The first index build needs internet for the approximately 79 MiB model download and write access to your home cache. Later searches run locally. Groq receives the posting, candidate name, extracted information and selected contribution text. Use only information suitable for external processing.

## Example

See the [simulated Capgemini posting](capgemini_sample.txt) and [63-word draft](capgemini_outreach.txt) from a separate live Groq test through the Streamlit form. The ETL fork ranked first with a cosine similarity of 0.738. No email was sent.

Input for Sam

> Data Engineer with Python, SQL, Airflow and PostgreSQL. Build ETL pipelines from REST APIs.

Example validated response

```json
{
  "role": "Data Engineer",
  "skills": ["Python", "SQL", "Airflow", "PostgreSQL"],
  "experience": "",
  "responsibilities": ["Build ETL pipelines from REST APIs"]
}
```

The local search ranked the ETL fork first. Example draft from the mocked test

```text
Subject: Data Engineer inquiry

Dear Hiring Team,

I am interested in building reliable ETL pipelines for your team.

In a fork of timur-rimsky's ETL pipeline I added API retries and a PostgreSQL upsert and wrote rollback tests.
https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline

Could we discuss your data engineering needs this week?

Best regards,
Sam
```

## Portfolio provenance

One-time review on 18 December 2026. Read each repository README alongside the implementation. The CSV is the knowledge base. Edit it and rerun `portfolio.py` to refresh the index. No GitHub client or token is needed. The first-person contribution column is approved text for this profile only. Replace it and the dataset before using another person's name.

| Repository evidence | What was checked |
|---|---|
| [Churn notebook](https://github.com/sagaruradi/Customer-Churn-Prediction/blob/main/churn_prediction_clean.ipynb) and [app](https://github.com/sagaruradi/Customer-Churn-Prediction/blob/main/app.py) | BankChurners, 80/20 stratified split. Saved confusion matrix gives (1685 + 252) / 2026 = 95.61% accuracy. Class 1 recall is only 0.78. |
| [ECG network](https://github.com/sagaruradi/ecg-arrhythmia-classification/blob/main/src/model.py) and [metrics](https://github.com/sagaruradi/ecg-arrhythmia-classification/blob/main/results/metrics.json) | Educational experiment on two test recordings. Weighted F1 is 0.8381. Results do not establish clinical performance. |
| [Tracking implementation](https://github.com/sagaruradi/YOLO-People-Tracking-Occupancy-Analytics/blob/main/src/main.py) | Detection, tracking and occupancy logic. No verified tracking benchmark included. |
| [Java DAO](https://github.com/sagaruradi/employee-management-system/blob/main/src/main/java/com/example/employees/EmployeeDao.java) and [integration tests](https://github.com/sagaruradi/employee-management-system/blob/main/src/test/java/com/example/employees/EmployeeDaoTest.java) | Included for JDBC database operations and integration testing beyond simple menu practice. |
| [ETL fork history](https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline/commits/main/) | [Upstream](https://github.com/timur-rimsky/api-airflow-postgres-etl-pipeline) supplied the pipeline, validation and Airflow DAG. Sagar's commits include [retries](https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline/commit/0c67489), [upsert](https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline/commit/63ecf15) and [failure tests](https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline/commit/d2d580c). |

The other four selected repositories are non-forks according to GitHub. This flag alone cannot establish sole authorship. The other public forks Finman, StoreFlow and first-contributions were excluded. The review also omitted small exercises, a second ECG repository and unverified CLV and log analyzer projects. Metrics are saved results checked against repository artifacts. No model was retrained. Empty metric fields indicate no verified model result or an inapplicable metric.

## Verification

Run `.\.venv\Scripts\python.exe -m pytest -q -rs`. Tests use real local MiniLM and Chroma, so populate the cache first. The live test automatically makes two Groq requests with a sample posting when a key is configured. It can consume quota. Use `-k "not live_groq"` to exclude it.

Windows Python 3.12.15 verification yielded 25 passed and one skipped for missing credentials. `uv pip check` reported 114 compatible packages. The tokenizer pin is intentional. Version 1.0.0 removed an API used by this Chroma encoder.

## Limitations and improvements

Cosine similarity is a ranking signal, not a hiring probability. A 0.40 cutoff can miss broad roles. MiniLM truncates long inputs. English exact-excerpt validation may reject paraphrases. JSON validation and draft checks cannot guarantee truthfulness. Inspect every claim and link. The app does not check eligibility or send mail.

Next steps could include a labeled relevance set to tune the cutoff, manual selection of matches, and a review step for extracted fields. See the [learning guide](LEARNING_GUIDE.md) and [interview guide](INTERVIEW_GUIDE.md).

## Attribution

Architectural inspiration came from [codebasics' Cold Mail Generator](https://github.com/codebasics/project-genai-cold-email-generator), copyright 2024 codebasics. Its [license file](https://github.com/codebasics/project-genai-cold-email-generator/blob/main/LICENSE) states MIT and its [README](https://github.com/codebasics/project-genai-cold-email-generator#readme) separately restricts commercial use without written permission. This independent educational implementation reuses the high-level workflow. No upstream source, assets or sample portfolio were copied. Consult the original terms before reusing upstream materials.
