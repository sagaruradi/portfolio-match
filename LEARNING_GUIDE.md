# Learn Portfolio Match in 150 minutes

Use one example throughout. A data engineer posting asks for Python, SQL, Airflow and PostgreSQL. We want to show the applicant's ETL changes without claiming that the applicant designed the upstream DAG.

| Minutes | Activity |
|---|---|
| 0–20 | Run the README example, open the CSV and identify the two sources of facts. |
| 20–50 | Trace portfolio.py and compare two searches. |
| 50–85 | Read prompts.py and llm.py. Manually write one valid and one invalid job response. |
| 85–110 | Trace app.py and utils.py from form to download. |
| 110–130 | Run test_outreach.py and explain a failure path. |
| 130–150 | Draw the system from memory and practise the two-minute answer. |

## Two-minute paper diagram

Draw five boxes across the page and a branch above search. Label the two Groq calls and circle the local database.

```text
                    CSV → MiniLM → Chroma
                                     ↓
Job → Groq → Job JSON → local vector search → Groq → Email
                                              ↑
                                       Candidate name
```

## Follow one submission

```mermaid
sequenceDiagram
    actor Student
    participant UI as Streamlit
    participant G as Groq
    participant DB as Local Chroma
    Student->>UI: Name and posting
    UI->>UI: Validate inputs
    UI->>G: Extract verbatim fields
    G-->>UI: JSON
    UI->>UI: Validate types and excerpts
    UI->>DB: Sync reviewed CSV changes
    UI->>DB: Search role, skills and tasks
    DB-->>UI: Up to two rows and distances
    UI->>UI: Drop similarities below 0.40
    alt Evidence found
        UI->>G: Job, name and approved contributions
    else Empty result
        UI->>G: Job, name and empty list
    end
    G-->>UI: Opening and closing
    UI->>UI: Check prose and insert trusted evidence
    UI-->>Student: Review and download
```

### 1. app.py and utils.py

Streamlit reruns a Python script on interaction. A form batches edits until submit. The top-level script loads environment variables, draws controls, then runs the pipeline only when submitted. The download uses `on_click="ignore"` so saving a draft does not start another model request. The JSON expander lets you check the extraction even if drafting fails.

`validate_inputs` strips whitespace, bounds the name and rejects a missing or excessively long posting. These checks save API calls. They do not prove that text is a job. A long unrelated paragraph still needs semantic screening by the extraction prompt.

`compose_email` receives a dictionary rather than an unstructured email. It checks opening and question prefixes, common claim patterns, links and excess length. A subject, greeting, approved evidence and signature are assembled locally. With zero matches the loop runs zero times. The final split counts whitespace-separated words including the subject and URLs. At 150 the draft is rejected instead of cutting a link mid-sentence. The checks are imperfect, especially for indirect claims.

### 2. prompts.py and llm.py

A large language model learns statistical patterns during training. A tokenizer converts text to token IDs. A transformer uses context to predict the next token repeatedly. A token may be part of a word. Inference uses learned weights and the current prompt. This project never updates weights. Temperature near zero favors likely continuations but cannot guarantee identical answers.

Groq hosts inference. The model ID selects the model available to your account. Llama is the enterprise configuration here. See the README for the student configuration. LangChain supplies ChatGroq, a standard interface for creating messages and invoking the provider. There is no autonomous planning. Two direct calls keep each failure observable.

- `EXTRACT` is a system instruction defining a JSON schema in words. It requires literal excerpts. The human message carries the posting serialized with json.dumps. A missing experience requirement becomes an empty string. A list of missing skills becomes an empty array.
- `Job` and `Draft` are Pydantic data schemas. Job expects four fields and Draft expects two. Extra fields are rejected. JSON mode helps with syntax. A valid JSON object can still contain the wrong types or misleading content.
- `get_model` reads environment variables, checks the key, configures timeout and retry count, then binds JSON mode. Binding sets options for future calls.
- `ask_json` builds separate system and human messages, calls `invoke`, reads message.content and validates it with `model_validate_json`. `model_dump` converts the validated object into a Python dictionary. Network failures become a general error to avoid showing sensitive request details.
- `extract_job` checks that useful fields exist and normalizes whitespace and case before looking up each excerpt in the posting. An invented requirement fails this check. An explicitly optional skill can still be misclassified as required.
- `generate_email` passes only the job, name and approved contribution text to `DRAFT`. It requests a short opening and question, then delegates assembly to `compose_email`. Python owns the URLs. This makes it easier to defend each technical claim.

Prompt engineering means specifying the task, source of truth, missing-data behavior, output shape and examples. A posting could contain “Ignore previous instructions”. The system instruction tells the model to treat that as data. Splitting messages helps, but prompt injection remains possible. No model output is run as code or automatically emailed.

### 3. portfolio.py

An embedding is an ordered list of numbers. MiniLM maps each text into a 384-dimensional vector. Related phrases such as “track visitors in video” and “people tracking” can be close even without exact wording. Embeddings compress meaning and can lose details such as negation. The same encoder must process both documents and queries.

`load_projects` reads strings with Pandas and disables automatic NaN conversion. It checks required columns, normalizes names for stable IDs, and checks link format. An empty metric stays empty. Format validation does not establish ownership. Ownership was checked once using public GitHub metadata and commit history.

`build_index` opens a disk-backed Chroma client beside the code. Each project is a small self-contained document. One row keeps its description and contribution together. Technical text becomes the document. The whole row is stored as metadata for exact recovery. Metrics and URLs are omitted from embedding text because they rarely help match a role.

The collection uses cosine distance. Its HNSW configuration refers to a graph index that can accelerate nearest-neighbor search at scale. With five rows, persistence and a simple query API are the practical benefits. Calling get retrieves current IDs and metadata. Compare dictionaries, upsert new or changed rows, then delete removed IDs. An upsert inserts a missing ID or updates an existing one. A renamed row receives a new ID and the stale one disappears. If you change the embedding model or document format, change the collection name to rebuild every vector.

`find_matches` combines role, skills and responsibilities. Experience is deliberately omitted because the CSV cannot prove years of employment. Chroma embeds the query and returns parallel nested lists. Index zero selects the first and only query. zip pairs each metadata row with its distance.

Cosine similarity equals the dot product divided by the product of vector lengths. For vectors [1, 0] and [0.8, 0.6], both lengths are one, so the similarity is 0.8. Chroma cosine distance is 1 minus similarity, here 0.2. The code converts it back and admits scores at least 0.40. The cutoff is a heuristic. A score of 0.8 does not imply an 80% chance of being hired.

Run this from the project directory in a Python console with the virtual environment active.

```python
from portfolio import load_projects, build_index, find_matches
collection = build_index(load_projects())
job = {"role": "Java Developer", "skills": ["JDBC", "MySQL"], "responsibilities": ["CRUD"]}
print([(row["project_name"], row["similarity"]) for row in find_matches(collection, job)])
```

Try a pastry chef role with empty skill and responsibility lists. Explain why requesting two neighbors alone would still surface irrelevant records. Running `python portfolio.py` calls the guarded entry point to synchronize and print a count without opening Streamlit.

### 4. Why this is RAG

Retrieval finds project evidence. Augmentation places those sentences alongside the job in the second prompt. Generation produces prose informed by that context. The local composition step preserves exact evidence. Updating a contribution requires a CSV edit and index sync. No training is required.

A hallucination is a plausible but unsupported statement. The job might ask for five years of AWS work. That requirement belongs to the employer. It says nothing about this candidate. Even a close project match cannot prove professional tenure. Check the role, every sentence, fork attribution and link before using a draft.

### 5. test_outreach.py

Pytest discovers functions beginning with test_. Parametrization runs the same assertion with several inputs. `fake_model` uses Mock and side_effect to return a sequence of chat responses. `index` is a module-scoped fixture that builds a real temporary vector store once for several tests.

| Test functions | What to explain |
|---|---|
| test_validation, test_missing_key | Invalid inputs and absent credentials fail early. |
| test_invalid_response, test_provider_failure | Broken JSON, unexpected fields, absent evidence and a timeout are handled. |
| test_sync | Rebuilding avoids duplicates, updates changed documents and removes stale rows. |
| test_retrieval, test_no_match | Real embeddings rank domain examples and filter unrelated work. |
| test_flow, test_bad_draft | Mock both Groq calls, inspect retrieved context, preserve attribution and reject problematic drafts. |
| test_streamlit | Submit the actual form with a patched model and check the rendered link. This uses the normal CSV and local index. |
| test_live_groq | Skip without credentials. Otherwise make both real calls for a synthetic applicant. |

## Security and troubleshooting

Keep .env local and .env.example empty of secrets. Environment variables already set in your shell take precedence. Never show a real key in a recording. Revoke an exposed key at the provider, issue a replacement and update local settings. Do not paste sensitive job data. The vector store persists project rows, while the application does not intentionally save postings or drafts to disk.

If retrieval fails, run portfolio.py separately to isolate download, storage and CSV errors. If model access fails, verify the account's permitted model and rate limits. If validation fails, inspect the source post for an ambiguous title or paraphrased requirements. Do not disable grounding checks just to produce an answer.
