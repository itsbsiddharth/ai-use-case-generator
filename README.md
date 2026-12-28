# AI Use Case Generator

[Try the browser demo](https://bsid-pilot-planner.vercel.app/) to download two sample pilots. The demo uses prewritten examples and keeps your inputs on your device.

For Gemini or live research, run the Streamlit app below. Enter a company and industry, choose a mode and select **Generate use cases**. Read the report in the app or save it with **Download report (.md)**.

| Mode | What you get | Server keys |
| --- | --- | --- |
| Local suggestions | Two prewritten pilots with data needs and success measures | None |
| Gemini | Two tailored pilots with experiments, data needs and success measures, without web search | `GEMINI_API_KEY` |
| Live research | Company research, use case proposals and resources from CrewAI using OpenAI and Tavily | `OPENAI_API_KEY` and `TAVILY_API_KEY` |

## Run locally

Use Python 3.12 in a fresh virtual environment. These commands cover Local suggestions and Gemini.

```sh
python -m pip install streamlit==1.54.0 python-dotenv==1.2.2
python -m streamlit run app.py
```

Try **Northwind Market** and **Retail** in **Local suggestions**. The first pilot asks a buyer to review ten products at risk of selling out each morning. Compare stockout days and excess inventory with the current reorder rules.

Local mode works offline after installation. The company name labels the report. Industry keywords select the first pilot for retail, manufacturing, healthcare, finance or logistics. Other industries get a customer support example. The second pilot covers drafting answers from approved guidance.

## Connect an optional provider

Set only the keys for the mode you want. Use server environment variables, an untracked `.env` beside `app.py` or top-level Streamlit secrets. Keep keys out of the form and version control. Restart Streamlit after changing configuration.

**Gemini** uses Google's [Gemini 3.1 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite) through the REST API. For example, add this line to your local `.env`, replacing the placeholder.

```dotenv
GEMINI_API_KEY=your_google_api_key
```

Choose **Gemini** and try **Northwind Market** with **Grocery delivery**. Check that the proposed workflows exist and that the suggested data is available. Gemini receives both fields and does no web research.

**Live research** requires the full dependencies. Run `python -m pip install -r requirements.txt`, configure both keys and restart the app. Inputs may go to OpenAI and Tavily. Check source links and company claims before using the report.

Use public information only in either online mode. Requests may incur charges against the server owner's account. Limit access before sharing a configured app. If a quota is exhausted, switch to **Local suggestions** or retry later.

## Test offline

Run `python -m unittest -v test_app` from the project directory. The tests simulate provider responses and need no credentials.

## Build the browser demo

Run `python build_demo.py` and open `dist/index.html`. The standalone page uses the examples in `src/report.py`. It has no server or API keys.
