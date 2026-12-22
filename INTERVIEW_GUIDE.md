# Capgemini technical interview practice

Use the following as rehearsal material. Demonstrate only what you have personally run and can explain.

## 30-second introduction

“I built a Python application that helps tailor job outreach to real portfolio work. It extracts requirements from a job description, searches five verified GitHub projects with local MiniLM embeddings and ChromaDB, then uses Groq to draft a short email. I kept links and contribution statements in the dataset so the model doesn't have to invent them. I tested retrieval, duplicate prevention, malformed responses and the Streamlit workflow.”

## Two-minute explanation

“Suppose I apply for a data engineering role. My public profile also contains computer vision and classification projects. Sending every link makes it difficult for a recruiter to see the most relevant work.

I started by checking the public repositories, README files, code and saved results. One important discovery was that the Airflow project is a fork. The original author provided the pipeline and DAG. My changes include retry handling, a PostgreSQL upsert and tests for failures. I stored a sentence describing those specific changes.

Pandas reads the CSV. Chroma's local MiniLM encoder converts each project into a vector. I use normalized project names as IDs and upsert changes, so repeated runs keep the index current.

At runtime, Streamlit collects a name and job description. LangChain calls Groq for structured JSON. I validate the types and check that extracted details occur in the original text. Then I embed the job role, skills and responsibilities and search Chroma using cosine distance. I keep up to two matches above a minimum similarity. If none qualifies, the email focuses on interest in the role.

The second model call receives the selected contribution sentences and writes an opening and closing. Python adds the approved evidence and links and checks the word count. The user reviews the result before sending it.

I tested the local search with real embeddings and the UI with mocked model responses. A limitation is that the cutoff is based on a handful of examples. I would next label job-project pairs and measure retrieval quality before tuning it.”

## Architecture and technology choices

Draw `CSV → MiniLM → Chroma` above `Streamlit → Groq extraction → search → Groq drafting → review`. Connect Chroma to search. Explain that the first line can run without a Groq key. Search is local. Both generation requests leave the device.

| Decision | Reason and trade-off |
|---|---|
| Python, Pandas and CSV | Easy to inspect five rows and update them manually. Concurrent editing is limited. |
| Streamlit | One Python script handles the form and rendering. Reruns require care. |
| LangChain and Groq | A small chat interface separates provider setup from business logic. Access and quotas depend on the account. |
| MiniLM and Chroma | CPU-friendly encoding and persistent nearest-neighbor retrieval. The first download requires network access. |
| Pydantic and Pytest | Validate contracts and replay errors without paying for live calls. Mocks cannot establish real model behavior. |

## 30 questions and answers

1. **What makes this a generative AI application?** A language model interprets unstructured job text and generates new outreach prose. Ranking itself is a vector search operation.

2. **Where exactly is RAG used?** The second call includes evidence retrieved for this particular job. The first call extracts the query fields.

3. **Why use two model calls?** Search needs a clean representation of the role before drafting. Splitting the work also lets me inspect extraction independently.

4. **What does LangChain do here?** ChatGroq converts message tuples and parameters into a provider request. The application controls the order of operations.

5. **Which model did you use?** The code supports Llama 3.3 70B for eligible enterprise accounts. The student example selects GPT-OSS 20B through Groq. State the actual configuration you ran and whether you tested it live.

6. **How do you distinguish Groq from the model?** Groq runs inference through an API. The selected model provides the learned parameters used to generate text.

7. **What is an embedding?** A numeric representation of text learned by a model. Related descriptions tend to point in similar directions.

8. **Why use MiniLM?** It can run locally on a CPU and returns compact 384-dimensional vectors. Its limited context favors concise project descriptions.

9. **What happens if you change encoders?** Re-embed all projects in a new collection. Equal vector dimensions alone do not guarantee compatible representations.

10. **How does cosine similarity work?** Divide the dot product by the product of the vector norms. For Chroma cosine distance 0.23, the similarity is 0.77.

11. **Why use Chroma with only five records?** A simple matrix would work. Chroma demonstrates persistence, metadata lookup and an index that can accommodate more projects.

12. **What is stored in Chroma?** Each normalized name is an ID. Each record has searchable document text, its embedding and the original CSV fields as metadata.

13. **How do you avoid duplicates?** Reject duplicate normalized names in the CSV. Compare saved rows by ID, upsert changed ones and delete IDs absent from the latest snapshot.

14. **Why omit years of experience from search?** A portfolio demonstrates work samples. It cannot establish employment duration.

15. **Why limit retrieval to two?** A concise email needs a clear focus. Two projects leave room for a short introduction, links and a closing.

16. **How did you choose 0.40?** It is an initial heuristic that worked on example postings. A labeled validation set would support a more defensible threshold.

17. **What if nothing matches?** An empty result skips evidence insertion. The prompt asks for an interest-only inquiry. The interface explains the missing projects.

18. **Why might semantic retrieval fail?** A short query may lack context. Related domains may share vocabulary. Exact tool names can be underweighted. I would evaluate a keyword-plus-vector ranking approach.

19. **Why validate JSON after asking for JSON?** Syntactically valid JSON can still have a string where a list belongs. Pydantic enforces the expected types and keys.

20. **How do you catch invented requirements?** Normalize case and whitespace and check each extracted phrase against the source. This can reject valid paraphrases or accept a phrase quoted out of context.

21. **How do you prevent invented GitHub links?** The approved URL comes from metadata and is inserted locally. The model is instructed to omit links and common URL patterns are rejected.

22. **Can the application guarantee factual emails?** No. It limits generated prose and uses reviewed evidence, but indirect claims can slip through. A person checks the draft.

23. **What is prompt injection in this context?** A posting might include commands asking the model to invent credentials. Separate messages, constrained fields and manual review reduce the risk.

24. **What happens during a provider outage?** The client has a timeout and limited retries. Failed requests produce a general error. The app does not pretend that it generated an email.

25. **How are secrets handled?** The server reads the key from the environment or an ignored .env file. The example contains no key. An exposed credential should be revoked.

26. **How did you verify the portfolio metrics?** The churn notebook saved 1,937 correct predictions out of 2,026. ECG metrics came from results/metrics.json for two held-out recordings. I checked saved outputs without retraining.

27. **Why mention churn recall alongside accuracy?** Of 325 class 1 examples, 252 were correctly identified. About 22% were missed despite 95.61% overall accuracy. Class imbalance can hide errors.

28. **What was your contribution to the fork?** The upstream author wrote the original ETL and Airflow DAG. My commits added API retries, the final upsert, migration checks, structured logs and failure tests. I can show the linked commits in the README.

29. **What did the tests actually prove?** Real MiniLM and Chroma returned expected sample matches. Mocked responses exercised the form, validation and error paths. The recorded run had 25 passes and one skipped live test because no key was configured.

30. **How would you evaluate a future version?** Label relevant projects for diverse jobs. Measure the fraction of returned projects that are relevant, the fraction of relevant projects retrieved, and false matches on unrelated jobs. Separately review factual errors and email length.

## Demo and discussion

Start with the README data engineering example. Show the fork link and explain exactly one commit. Then try an unrelated posting about baking wedding cakes. Explain the empty result. Without a key, use the local console example in the learning guide and the mocked Streamlit test. Clearly label the mocked draft.

The main limitations are the small English dataset, manual updates, external inference, imperfect wording checks and an uncalibrated cutoff. Prioritize a larger evaluation set, editable extraction results and manual match approval before adding more infrastructure.
