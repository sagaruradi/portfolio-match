from pathlib import Path
import re

import chromadb
import pandas as pd
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

ROOT = Path(__file__).resolve().parent
MIN_SIMILARITY = 0.40


def load_projects(path=ROOT / "portfolio.csv"):
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    projects = {}
    fields = ["project_name", "problem", "description", "languages", "technologies",
              "features", "skills", "github", "metrics", "contribution"]
    for row in table[fields].to_dict("records"):
        project = {key: value.strip() for key, value in row.items()}
        key = " ".join(project["project_name"].casefold().split())
        if not key or not project["description"] or not project["contribution"] or key in projects:
            raise ValueError("Use unique project names and nonempty descriptions and contributions.")
        if project["github"] and not re.fullmatch(
            r"https://github\.com/[\w-]+/[\w.-]+", project["github"]
        ):
            raise ValueError("Use a GitHub repository URL or leave it blank.")
        projects[key] = project
    return projects


def build_index(projects, directory=ROOT / ".chroma", embedder=None):
    client = chromadb.PersistentClient(path=str(directory))
    collection = client.get_or_create_collection(
        name="portfolio_minilm_v1",
        configuration={"hnsw": {"space": "cosine"}},
        embedding_function=embedder if embedder is not None else DefaultEmbeddingFunction(),
    )
    existing = collection.get(include=["metadatas"])
    saved = dict(zip(existing["ids"], existing["metadatas"]))
    # Encode only new or changed rows. Stable names keep reruns idempotent.
    changed = [key for key, row in projects.items() if saved.get(key) != row]
    if changed:
        collection.upsert(
            ids=changed,
            metadatas=[projects[key] for key in changed],
            documents=[" ".join(projects[key][field] for field in
                                ("project_name", "description", "technologies", "skills",
                                 "languages", "features", "problem", "contribution"))
                       for key in changed],
        )
    removed = set(saved) - set(projects)
    if removed:
        collection.delete(ids=list(removed))
    return collection


def find_matches(collection, job):
    count = collection.count()
    if not count:
        return []
    query = " ".join([job["role"], *job["skills"], *job["responsibilities"]])
    result = collection.query(query_texts=[query], n_results=min(2, count))
    return [
        {**row, "similarity": round(1 - distance, 3)}
        for row, distance in zip(result["metadatas"][0], result["distances"][0])
        if 1 - distance >= MIN_SIMILARITY
    ]


if __name__ == "__main__":
    print("Indexed projects:", build_index(load_projects()).count())
