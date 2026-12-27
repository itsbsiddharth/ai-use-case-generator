import re


# Each idea includes an experiment, the inputs it needs and a success measure.
IDEAS = {
    "retail|ecommerce|e-commerce|grocery|supermarket": (
        "Flag likely stockouts",
        "Rank items by the chance of running out before the next delivery. "
        "Have a buyer review the ten highest risks each morning.",
        "Daily sales, stock counts, promotions and supplier lead times",
        "Compare stockout days and excess inventory against current reorder rules",
    ),
    "manufacturing|industrial|automotive": (
        "Prioritize equipment inspections",
        "Flag unusual sensor readings on one production line for technician review.",
        "Sensor histories, maintenance logs and downtime records",
        "Compare warning time before failures and false alarms per shift",
    ),
    "healthcare|health|hospital|clinic": (
        "Forecast appointment demand",
        "Forecast weekly appointment counts by department for a scheduling team.",
        "Aggregated booking counts, holidays and available slots",
        "Compare weekly forecast error against using the previous week's total",
    ),
    "banking|finance|financial|insurance": (
        "Route incoming documents",
        "Classify redacted forms by document type. Send uncertain cases to a reviewer.",
        "Redacted sample forms and verified routing labels",
        "Compare misroutes and handling time with manual sorting",
    ),
    "logistics|shipping|transportation": (
        "Flag deliveries at risk of delay",
        "Rank shipments for dispatcher review before the promised delivery time.",
        "Route histories, scan times and delivery commitments",
        "Compare late deliveries detected and false alerts against existing rules",
    ),
}

GENERAL = (
    "Group recurring customer issues",
    "Cluster anonymized support requests and ask staff to label the largest groups. "
    "Use the results to choose one process or help article to improve.",
    "Redacted requests, resolution notes and existing issue tags",
    "Compare repeat requests per week before and after the change",
)
DRAFTING = (
    "Draft answers from approved guidance",
    "Retrieve relevant passages from internal guides and draft a response with links. "
    "Require staff approval and leave unsupported questions unanswered.",
    "Current policy documents and a set of previously answered questions",
    "Compare review time and factual errors against fully manual answers",
)


def suggestions(industry):
    first = next(
        (idea for terms, idea in IDEAS.items()
         if re.search(rf"\b({terms})\b", industry, re.I)),
        GENERAL,
    )
    return [first, DRAFTING]


def pilot_sections(pilots):
    sections = []
    for title, pilot, data, metric in pilots:
        sections.append((title, f"{pilot}\n\n**Data needed**  \n{data}.\n\n"
                                f"**Measure**  \n{metric}."))
    sections.append(("Before starting", "Confirm the workflow exists and agree on a success "
                     "threshold with its owner. Test on approved historical data first. "
                     "Keep a separate sample for evaluation and review mistakes before rollout."))
    return sections


def local_sections(industry):
    return pilot_sections(suggestions(industry))


def report(company, industry, mode, sections):
    def label(value):
        return re.sub(r"([^\w ])", r"\\\1", " ".join(value.split()))

    note = {
        "Local suggestions": "Local suggestions | Prewritten examples selected by industry. "
                             "The company name is a label only. No web research or AI model was used.",
        "Gemini": "Gemini | AI-generated proposals. No web research. Verify assumptions before use.",
        "Live research": "Live research | AI-generated. Verify claims and source links before use.",
    }[mode]
    parts = [f"# AI use cases for {label(company)}", f"**Industry**  \n{label(industry)}", note]
    parts.extend(f"## {title}\n\n{body}" for title, body in sections)
    return "\n\n".join(parts) + "\n"
