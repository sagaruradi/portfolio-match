# Portfolio Match

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-F55036)
![ChromaDB](https://img.shields.io/badge/ChromaDB-563C84)
![MiniLM](https://img.shields.io/badge/Embeddings-MiniLM-226858)

Portfolio Match turns a job description into a personalized outreach email under 150 words. It searches a curated GitHub portfolio for relevant work and includes the candidate’s documented contributions and repository links. The applicant reviews the draft before sending it.

**[Open live demo](https://sagaruradi-portfolio-match-app-iupeu2.streamlit.app/) · [Sample posting](capgemini_sample.txt) · [Generated email](capgemini_outreach.txt) · [Portfolio](portfolio.csv)**

## Live example

For a simulated Capgemini **Junior Data Engineer** opening, the app ranked [Sagar’s ETL fork](https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline) first with a cosine similarity of **0.738**. The draft credits the original pipeline author and highlights Sagar’s work on retries, PostgreSQL upserts and rollback tests.

The screenshot shows a **65-word draft** from a live Groq run. Wording can vary across runs. The app never sends email.

![Streamlit results showing the extracted role, matching ETL repository and outreach draft](docs/screenshots/results.png)

<details>
<summary>View the job description in Streamlit</summary>

![Streamlit form filled with Sagar’s name and the sample Capgemini posting](docs/screenshots/posting.png)

</details>

<details>
<summary>Read the 63-word email from the original live Groq test</summary>

> **Subject: Junior Data Engineer inquiry**
>
> Dear Hiring Team,
>
> I am interested in building and maintaining ETL pipelines that ingest data from REST APIs and load clean data into PostgreSQL.
>
> In a fork of timur-rimsky's ETL pipeline I added API retries and a PostgreSQL upsert and wrote rollback tests.<br>
> https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline
>
> Could we discuss how this work relates to your current priorities?
>
> Best regards,<br>
> Sagar

</details>

## How it works

A job listing describes what an employer wants. The portfolio records what the applicant has done. Portfolio Match uses retrieval-augmented generation (RAG) to keep those sources separate.

```mermaid
flowchart TD
    A[Job description] --> B[Groq extracts requirements]
    B --> C[Validate JSON and check excerpts]
    D[Portfolio CSV] --> E[Local MiniLM embeddings]
    E --> F[(ChromaDB)]
    C --> G[Semantic search]
    F --> G
    G --> H[Up to two relevant projects]
    C --> I[Groq drafts opening and closing]
    H --> I
    I --> J[Python adds approved evidence and links]
    H --> J
    J --> K[Review, copy or download]
```

1. **Extract** — LangChain calls Groq for the role, required skills, experience and responsibilities. Pydantic checks the JSON structure. Python checks the extracted phrases against the posting.
2. **Retrieve** — Pandas loads the portfolio. ChromaDB persists local MiniLM embeddings and updates changed records. Search uses the role, skills and responsibilities, retaining up to two projects with cosine similarity of at least 0.40.
3. **Draft** — Groq receives the candidate’s name, job details and selected contribution summaries. Python inserts the exact project sentences and GitHub links and enforces the 149-word limit. When no project qualifies, the app drafts an inquiry without project evidence.

## Portfolio evidence

The [five-project CSV](portfolio.csv) comes from a one-time review of [Sagar’s public repositories](https://github.com/sagaruradi). The app makes no GitHub requests during generation.

| Project | Evidence |
|---|---|
| [Bank customer churn](https://github.com/sagaruradi/Customer-Churn-Prediction/blob/main/churn_prediction_clean.ipynb) | Random Forest on BankChurners. The saved test output shows 95.61% accuracy and 0.78 recall for churners. |
| [ECG classification](https://github.com/sagaruradi/ecg-arrhythmia-classification/blob/main/results/metrics.json) | Educational 1D CNN experiment with 0.8381 weighted F1 on two held-out recordings. |
| [Occupancy analytics](https://github.com/sagaruradi/YOLO-People-Tracking-Occupancy-Analytics/blob/main/src/main.py) | YOLO11 and ByteTrack count directional crossings in video. |
| [Employee directory](https://github.com/sagaruradi/employee-management-system/blob/main/src/main/java/com/example/employees/EmployeeDao.java) | Java and JDBC support MySQL record updates and department searches. |
| [ETL fork](https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline/commits/main/) | [Upstream](https://github.com/timur-rimsky/api-airflow-postgres-etl-pipeline) supplied the pipeline and Airflow DAG. Sagar added [retries](https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline/commit/0c67489), an [upsert](https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline/commit/63ecf15) and [failure tests](https://github.com/sagaruradi/api-airflow-postgres-etl-pipeline/commit/d2d580c). |

Metrics come from saved evaluation results. The portfolio review did not rerun training.

## Run locally

**Using your own profile?** Replace the sample rows in `portfolio.csv`, including the first-person `contribution` text and repository links. Changing the name in Streamlit only changes the candidate name used for drafting and signing.

Install Git and Python 3.12, then run these commands in PowerShell.

```powershell
git clone https://github.com/sagaruradi/portfolio-match.git
cd portfolio-match
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

If using uv instead, run `uv venv --python 3.12 .venv` and `uv pip install -r requirements.txt`. On macOS/Linux use `python3.12 -m venv .venv` and replace the Windows executable path with `.venv/bin/python`. Use `cp .env.example .env` in place of `Copy-Item` on those systems.

1. Create a [Groq key](https://console.groq.com/keys). Run `Copy-Item .env.example .env` once if you do not already have a .env file. Set `GROQ_API_KEY` in that local file. Keep the key private.
2. Set `GROQ_MODEL=llama-3.3-70b-versatile` for eligible enterprise accounts. Groq [ended free and developer access to these Llama models on August 16, 2026](https://console.groq.com/docs/deprecations). The example selects `openai/gpt-oss-20b` for students. With no model variable the code selects Llama. Check [current model access](https://console.groq.com/docs/models) and restart after changes.
3. Run the following commands. The first command also works without a Groq key.

```powershell
.\.venv\Scripts\python.exe portfolio.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [localhost](http://localhost:8501), enter your name, paste the posting and submit. The first index build needs internet for the approximately 79 MiB model download and write access to your home cache. Later searches run locally. Groq receives the posting, candidate name, extracted information and selected contribution text. Use only information suitable for external processing.

## Verification

**26 tests passed in 17.94 seconds** on Windows with Python 3.12, including the live Groq test. A separate browser run verified the Streamlit form, project match and rendered email shown above.

The [test suite](test_outreach.py) covers input validation, malformed responses, provider errors, duplicate prevention, semantic ranking, unrelated jobs and the Streamlit workflow. It uses real local embeddings and a mix of mocked and live Groq calls.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -rs
```

The live test skips automatically without a key. With a key it consumes API quota. Add `-k "not live_groq"` to exclude it. Run `portfolio.py` first to cache the embedding model.

## Limitations and improvements

Cosine similarity is a ranking signal, not a hiring probability. A 0.40 cutoff can miss broad roles. MiniLM truncates long inputs. English exact-excerpt validation may reject paraphrases. JSON validation and draft checks cannot guarantee truthfulness. Inspect every claim and link. The app does not check eligibility or send mail.

Next steps could include a labeled relevance set to tune the cutoff, manual selection of matches, and a review step for extracted fields. See the [learning guide](LEARNING_GUIDE.md) and [interview guide](INTERVIEW_GUIDE.md).

## Attribution

Architectural inspiration came from [codebasics' Cold Mail Generator](https://github.com/codebasics/project-genai-cold-email-generator), copyright 2024 codebasics. Its [license file](https://github.com/codebasics/project-genai-cold-email-generator/blob/main/LICENSE) states MIT and its [README](https://github.com/codebasics/project-genai-cold-email-generator#readme) separately restricts commercial use without written permission. This independent educational implementation reuses the high-level workflow. No upstream source, assets or sample portfolio were copied. Consult the original terms before reusing upstream materials.
