import json
import os
from unittest.mock import Mock, patch

import pytest
from dotenv import load_dotenv
from streamlit.testing.v1 import AppTest

from llm import extract_job, generate_email, get_model
from portfolio import build_index, find_matches, load_projects
from utils import compose_email, validate_inputs

load_dotenv()
POST = "Data Engineer with Python, SQL, Airflow and PostgreSQL. Build ETL pipelines from REST APIs."
JOB = dict(role="Data Engineer", skills=["Python", "SQL", "Airflow", "PostgreSQL"],
           experience="", responsibilities=["Build ETL pipelines from REST APIs"])
DRAFT = dict(opening="I am interested in building reliable ETL pipelines for your team.",
             closing="Could we discuss your data engineering needs this week?")


def fake_model(*outputs):
    model = Mock()
    model.invoke.side_effect = [Mock(content=json.dumps(value)) for value in outputs]
    return model


@pytest.mark.parametrize("name,post", [("", POST), ("A\nB", POST), ("Sam", " "),
                                       ("Sam", "a " * 6100), ("Sam", "!!! " * 20)])
def test_validation(name, post):
    with pytest.raises(ValueError):
        validate_inputs(name, post)


@pytest.mark.parametrize("value", ["bad", None, [], {}, dict(JOB, skills="Python"),
                                   dict(JOB, experience="5 years"), dict(JOB, extra=True)])
def test_invalid_response(value):
    model = fake_model(value)
    if value == "bad":
        model.invoke.side_effect = [Mock(content="{broken")]
    with pytest.raises(ValueError):
        extract_job(model, POST)


def test_missing_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        get_model()


def test_provider_failure():
    model = Mock()
    model.invoke.side_effect = TimeoutError("private")
    with pytest.raises(RuntimeError, match="Groq request failed") as caught:
        extract_job(model, POST)
    assert "private" not in str(caught.value)


def test_sync(tmp_path):
    projects = load_projects()
    assert len(projects) == 5
    build_index(projects, tmp_path)
    collection = build_index(projects, tmp_path)
    assert collection.count() == 5
    key = next(iter(projects))
    projects[key]["description"] = "Updated description"
    projects.popitem()
    collection = build_index(projects, tmp_path)
    assert collection.count() == 4
    assert "Updated description" in collection.get(ids=[key])["documents"][0]
    assert find_matches(build_index({}, tmp_path), JOB) == []


@pytest.fixture(scope="module")
def index(tmp_path_factory):
    return build_index(load_projects(), tmp_path_factory.mktemp("index"))


@pytest.mark.parametrize("query,expected", [
    ("Java Developer JDBC MySQL CRUD", "Employee"),
    ("computer vision engineer tracking people in videos", "YOLO"),
    ("Data Scientist Python machine learning predict customer churn", "Bank"),
    ("ECG signal processing PyTorch", "ECG"),
])
def test_retrieval(index, query, expected):
    job = dict(role=query, skills=[], responsibilities=[])
    assert find_matches(index, job)[0]["project_name"].startswith(expected)


def test_flow(index):
    model = fake_model(JOB, DRAFT)
    job = extract_job(model, POST)
    assert job == JOB
    matches = find_matches(index, job)
    email = generate_email(model, "Sam", job, matches)
    assert "fork of timur-rimsky" in email and matches[0]["github"] in email
    assert len(email.split()) < 150 and email.endswith("Sam")
    assert matches[0]["contribution"] in model.invoke.call_args.args[0][1][1]


def test_no_match(index):
    job = dict(role="Pastry chef", skills=[], responsibilities=["make wedding cakes"])
    assert find_matches(index, job) == []
    draft = dict(opening="I am interested in making wedding cakes.", closing="Could we talk?")
    assert "github" not in generate_email(fake_model(draft), "Sam", job, [])


@pytest.mark.parametrize("text", ["I have five years of experience.", "I am interested in https://fake.org",
                                  "I am interested in " + "work " * 70])
def test_bad_draft(text):
    with pytest.raises(ValueError):
        compose_email("Sam", JOB, [], dict(DRAFT, opening=text))


def test_streamlit():
    with patch("llm.get_model", return_value=fake_model(JOB, DRAFT)):
        app = AppTest.from_file("app.py").run(timeout=40)
        app.text_input[0].set_value("Sam")
        app.text_area[0].set_value(POST)
        app.button[0].click().run(timeout=40)
        assert not app.exception and not app.error
        assert "api-airflow-postgres" in app.code[0].value


@pytest.mark.skipif(not os.getenv("GROQ_API_KEY"), reason="No Groq credential")
def test_live_groq():
    model = get_model()
    job = extract_job(model, POST)
    matches = find_matches(build_index(load_projects()), job)
    assert len(generate_email(model, "Sam", job, matches).split()) < 150
