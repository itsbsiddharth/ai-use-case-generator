import os
from pathlib import Path

import streamlit as st

from src.report import local_sections, report


def configure_live():
    if not all(os.getenv(key) for key in ("OPENAI_API_KEY", "TAVILY_API_KEY")):
        from dotenv import load_dotenv
        load_dotenv(Path(__file__).with_name(".env"))

    missing = []
    for name in ("OPENAI_API_KEY", "TAVILY_API_KEY"):
        if not os.getenv(name):
            try:
                value = st.secrets.get(name)
            except FileNotFoundError:
                value = None
            if value:
                os.environ[name] = value
            else:
                missing.append(name)
    return missing


def live_sections(company, industry):
    from src.main import crew

    outputs = crew(company, industry)["tasks_output"]
    titles = ("Market research", "Use case proposal", "Resources and feasibility")
    if len(outputs) != len(titles) or any(not item or not item.raw.strip() for item in outputs):
        raise ValueError("Incomplete research")
    return [(title, item.raw) for title, item in zip(titles, outputs)]


st.set_page_config(page_title="AI Use Case Generator", page_icon=":material/experiment:")
st.caption("FIELD NOTES    /    PILOT PLANNER")

st.title("AI Use Case Generator")
st.write("Choose a workflow to test, see what data it needs and decide how to measure it.")
mode = st.radio("Mode", ["Local suggestions", "Live research"], horizontal=True)
live = mode == "Live research"
if live:
    st.caption("Uses OpenAI and Tavily. Inputs may be shared with both services and incur charges.")
else:
    st.caption("No keys needed. Get two prewritten pilot ideas based on the industry. "
               "The company name labels your report.")

with st.form("generator"):
    left, right = st.columns(2)
    company = left.text_input("Company name", placeholder="Northwind Market").strip()
    industry = right.text_input("Industry", placeholder="Retail").strip()
    if not live:
        st.caption("Try retail, manufacturing, healthcare, finance or logistics. Other industries get a support example.")
    submitted = st.form_submit_button("Generate use cases", type="primary")

if not live and "result" not in st.session_state and not submitted:
    with st.container(border=True):
        st.caption("SAMPLE PILOT    /    RETAIL")
        st.subheader("Flag likely stockouts")
        st.write("Ask a buyer to review ten products each morning. Track days out of stock alongside excess inventory.")

if submitted:
    st.session_state.pop("result", None)
    if not company or not industry:
        st.error("Enter both a company name and an industry.")
    else:
        try:
            missing = configure_live() if live else []
            if missing:
                st.error("Live research needs " + " and ".join(missing)
                         + ". Configure the missing keys or select Local suggestions.")
            else:
                if live:
                    with st.spinner("Researching the company and finding resources..."):
                        sections = live_sections(company, industry)
                else:
                    sections = local_sections(industry)
                st.session_state.result = (mode, report(company, industry, live, sections))
        except Exception:
            if live:
                st.error("Research failed. Check dependencies, keys, network and provider quotas, "
                         "or try Local suggestions.")
            else:
                st.error("Could not build the local report. Reload the page and try again.")

if "result" in st.session_state:
    previous_mode, markdown = st.session_state.result
    if previous_mode == mode:
        st.download_button("Download report (.md)", markdown, "ai-use-cases.md", "text/markdown")
        with st.container(border=True):
            st.markdown(markdown)
