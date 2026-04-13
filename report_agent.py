# report_agent.py
# Agent 3 — Report Agent

import time
import os
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY_AGENT3")
MODEL_NAME = "gemini-2.5-flash"

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}


def generate_with_retry(model, prompt):
    """Call generate_content with automatic retry on 429 rate limit errors."""
    max_retries = 5
    for attempt in range(max_retries):
        try:
            return model.generate_content(prompt)
        except Exception as e:
            error_str = str(e)
            if "429" in error_str and attempt < max_retries - 1:
                wait = 20 + (attempt * 10)
                print(f"    [Rate Limit] Waiting {wait}s before retry {attempt + 2}/{max_retries}...")
                time.sleep(wait)
            else:
                print(f"    [ERROR] Report generation failed after {attempt + 1} attempts: {e}")
                raise


def run_report_agent(tool_results: list[dict], stats: dict) -> str:
    """
    Generates a structured diagnostic report based on tool results.
    """
    print("\n[Agent 3 — Report] Generating final diagnostic report...")

    genai.configure(api_key=GEMINI_API_KEY)

    # Sort results so Critical/High findings are processed first
    sorted_results = sorted(
        tool_results,
        key=lambda r: SEVERITY_ORDER.get(r.get("severity", "LOW"), 3)
    )

    results_text = "\n".join(
        f"- [{r['severity']}] {r['sensor']}: {r['message']}"
        for r in sorted_results
    )

    prompt = f"""
You are an expert automotive diagnostic AI.
Review these findings from the last {stats['rows_analysed']} rows of engine sensor data:

{results_text}

Write a professional diagnostic report using EXACTLY the headers below.
Rules:
- Use plain text only. No markdown, no **, no #, no special characters.
- Be factual. Only report what the sensor data shows. Do not invent issues.
- Keep each section concise and clear.

1. OVERALL ASSESSMENT
(One sentence summary of overall engine health)

2. CRITICAL/HIGH FINDINGS
(Detail any serious issues. Use bullet points starting with *. Write NONE if no issues.)

3. MEDIUM/LOW OBSERVATIONS
(List minor items to monitor. Use bullet points starting with *. Write NONE if no items.)

4. RECOMMENDED ACTIONS
(Numbered list of actions in priority order based on findings above only)

5. PROGNOSIS
(What happens if the recommended actions are not taken)
""".strip()

    model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        generation_config=genai.GenerationConfig(temperature=0.2)
    )

    response = generate_with_retry(model, prompt)
    report = response.text.strip()

    # Format the final output cleanly
    border     = "=" * 60
    thin_line  = "-" * 60

    formatted = f"""
{border}
   ENGINE DIAGNOSTIC REPORT
   Data Points Analysed : {stats['rows_analysed']} rows
   Findings Evaluated   : {len(tool_results)}
{border}

{report}

{thin_line}
   END OF REPORT
{border}
"""
    return formatted.strip()