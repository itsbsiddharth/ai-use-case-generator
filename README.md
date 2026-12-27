# AI Use Case Generator

In local mode, enter a company and industry to get two pilot ideas, the data each needs and a way to measure results. Download the plan as Markdown.

For example, try **Northwind Market** and **Retail**. The first pilot asks a buyer to review ten products at risk of selling out each morning. Compare stockout days and excess inventory with the current reorder rules.

## Run locally

Use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install streamlit==1.41.1 python-dotenv==1.0.0
python -m streamlit run app.py
```

**Local suggestions** works offline after installation. It matches keywords for retail, manufacturing, healthcare, finance and logistics. Other industries get a customer support example. The company name labels the report. This mode uses prewritten examples and never calls a model.

## Live research

Install the optional dependencies with `python -m pip install -r requirements.txt`. Set `OPENAI_API_KEY` and `TAVILY_API_KEY` in your environment or an untracked local `.env` file. Restart Streamlit and choose **Live research**.

CrewAI uses OpenAI and Tavily to research the company, propose pilots and find resources. Use public information only. Requests can cost money. Verify the sources before acting on a report.

Run `python -m unittest -v test_app` to test the form and reports. The live tests use simulated responses.
