import json
import os

from langchain_groq import ChatGroq
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from prompts import DRAFT, EXTRACT
from utils import compose_email


class Job(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    role: str = Field(max_length=120)
    skills: list[str]
    experience: str
    responsibilities: list[str]


class Draft(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    opening: str
    closing: str


def get_model():
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        raise ValueError("Add GROQ_API_KEY in .env and restart Streamlit.")
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()
    return ChatGroq(api_key=key, model=model, temperature=0, timeout=35, max_retries=1).bind(
        response_format={"type": "json_object"}
    )


def ask_json(model, instructions, data, schema):
    messages = [("system", instructions), ("human", json.dumps(data, ensure_ascii=False))]
    try:
        response = model.invoke(messages)
    except Exception:
        raise RuntimeError("Groq request failed. Check key, model access, limits and connection.") from None
    try:
        return schema.model_validate_json(response.content).model_dump()
    except (ValidationError, TypeError, AttributeError):
        raise ValueError("Invalid JSON or unexpected fields from Groq. Please retry.") from None


def extract_job(model, posting):
    job = ask_json(model, EXTRACT, {"posting": posting}, Job)
    if not (job["role"] or any(job["skills"]) or any(job["responsibilities"])):
        raise ValueError("No job information found. Include a role, skills or responsibilities.")
    if any(c in job["role"] for c in "\r\n@:") or "www." in job["role"].lower():
        raise ValueError("Unexpected job title. Check the posting.")
    source = " ".join(posting.lower().split())
    for item in [job["role"], job["experience"], *job["skills"], *job["responsibilities"]]:
        if " ".join(item.lower().split()) not in source:
            raise ValueError("Extracted details were absent from the posting. Please retry.")
    return job


def generate_email(model, name, job, projects):
    data = {"candidate": name, "job": job,
            "projects": [p["contribution"] for p in projects]}
    draft = ask_json(model, DRAFT, data, Draft)
    return compose_email(name, job, projects, draft)
