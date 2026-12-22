import streamlit as st
from dotenv import load_dotenv

from llm import extract_job, generate_email, get_model
from portfolio import build_index, find_matches, load_projects
from utils import validate_inputs

load_dotenv()
st.set_page_config(page_title="Portfolio Match", page_icon="✉")
st.title("Portfolio Match")
st.write("Find relevant work and draft a short introduction for a hiring team.")
st.caption("Groq receives your posting, name and matched contribution summaries. Remove confidential details.")
with st.form("outreach"):
    name = st.text_input("Your name", max_chars=70)
    posting = st.text_area("Job description", height=225, max_chars=12000,
                           placeholder="Paste the role, required skills and responsibilities…")
    submitted = st.form_submit_button("Match projects and draft email", type="primary")

if submitted:
    try:
        name, posting = validate_inputs(name, posting)
        model = get_model()
        with st.spinner("Reading the job description…"):
            job = extract_job(model, posting)
        st.subheader(job["role"] or "Role unspecified")
        st.text("Required skills · " + (", ".join(job["skills"]) or "Unspecified"))
        with st.expander("Job details as JSON"):
            st.json(job)
        with st.spinner("Searching local projects… First run downloads MiniLM."):
            matches = find_matches(build_index(load_projects()), job)
        st.subheader("Matching projects")
        if not matches:
            st.info("No close match. The draft will focus on your interest in the role.")
        for project in matches:
            with st.container(border=True):
                st.write("**" + project["project_name"] + "**")
                st.write(project["contribution"])
                st.caption(f"Cosine similarity {project['similarity']:.3f}")
                if project["github"]:
                    st.link_button("View on GitHub", project["github"])
        with st.spinner("Drafting your email…"):
            email = generate_email(model, name, job, matches)
        st.subheader("Outreach draft")
        st.caption(f"{len(email.split())} words · Review every claim before sending.")
        st.code(email, language=None, wrap_lines=True)
        st.download_button("Download email", email, "outreach.txt", "text/plain", on_click="ignore")
    except (ValueError, RuntimeError) as error:
        st.error(str(error))
    except Exception:
        st.error("Could not complete the request. Check the CSV, model download and local database.")
