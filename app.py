import os
from pathlib import Path

import streamlit as st

from src.gemini import GeminiError, gemini_sections
from src.report import local_sections, pilot_sections, report


def server_key(name):
    if os.getenv(name):
        return os.environ[name].strip()
    from dotenv import dotenv_values

    value = dotenv_values(Path(__file__).with_name(".env")).get(name)
    if not value:
        try:
            value = st.secrets.get(name)
        except FileNotFoundError:
            return ""
    return (value or "").strip()


def configure_live():
    missing = []
    for name in ("OPENAI_API_KEY", "TAVILY_API_KEY"):
        value = server_key(name)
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
st.write("Turn a company and industry into a pilot plan you can download.")
mode = st.radio("Mode", ["Local suggestions", "Gemini", "Live research"], horizontal=True)
local = mode == "Local suggestions"
live = mode == "Live research"
if live:
    st.caption("Uses OpenAI and Tavily. Inputs may be shared with both services and incur charges.")
elif mode == "Gemini":
    st.caption("Get two tailored pilots without web search. Google receives both fields. "
               "Use public information only. Requests may incur charges.")
else:
    st.caption("No keys needed. Get two prewritten pilot ideas based on the industry. "
               "The company name labels your report.")

with st.form("generator"):
    left, right = st.columns(2)
    company = left.text_input("Company name", placeholder="Northwind Market", max_chars=120).strip()
    industry = right.text_input("Industry", placeholder="Retail", max_chars=120).strip()
    if local:
        st.caption("Try retail, manufacturing, healthcare, finance or logistics. Other industries get a support example.")
    submitted = st.form_submit_button("Generate use cases", type="primary")

if local and "result" not in st.session_state and not submitted:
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
            gemini_key = server_key("GEMINI_API_KEY") if mode == "Gemini" else None
            missing = configure_live() if live else []
            if mode == "Gemini" and not gemini_key:
                missing.append("GEMINI_API_KEY")
            if missing:
                st.error(mode + " needs " + " and ".join(missing)
                         + ". Configure the server or select Local suggestions.")
            else:
                if live:
                    with st.spinner("Researching the company and finding resources..."):
                        sections = live_sections(company, industry)
                elif mode == "Gemini":
                    with st.spinner("Designing two pilots with Gemini..."):
                        sections = pilot_sections(gemini_sections(company, industry, gemini_key))
                else:
                    sections = local_sections(industry)
                st.session_state.result = (mode, report(company, industry, mode, sections))
        except GeminiError as error:
            st.error(str(error))
        except Exception:
            if mode == "Gemini":
                st.error("Could not generate a Gemini report. Check server configuration or try Local suggestions.")
            elif live:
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
