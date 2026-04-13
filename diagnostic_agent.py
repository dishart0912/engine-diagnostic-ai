# diagnostic_agent.py
# Agent 2 — Diagnostic Agent
import os
import json
import time
import google.generativeai as genai
from agent_tools import TOOL_REGISTRY, TOOL_DECLARATIONS
from dotenv import load_dotenv
load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY_AGENT2")
MODEL_NAME = "gemini-2.5-flash"


def build_system_prompt() -> str:
    return (
        "You are an expert automotive diagnostic AI agent. "
        "You receive engine sensor statistics and must decide which diagnostic tools to call. "
        "You MUST call ALL relevant tools to perform a thorough multi-system analysis. "
        "Do not skip any tool unless you have a clear reason. "
        "After receiving all tool results, you will pass them to the report agent — "
        "do NOT generate the final report yourself in this step."
    )


def build_user_prompt(stats: dict) -> str:
    s = stats
    return f"""
Engine sensor statistics from the last {s['rows_analysed']} data points:

- Coolant Temperature : avg={s['coolant_temp']['avg']}°C, min={s['coolant_temp']['min']}°C, max={s['coolant_temp']['max']}°C
- Manifold Pressure   : avg={s['map_kpa']['avg']} kPa, min={s['map_kpa']['min']} kPa, max={s['map_kpa']['max']} kPa
- Engine RPM          : avg={s['rpm']['avg']}, min={s['rpm']['min']}, max={s['rpm']['max']}
- Vehicle Speed       : avg={s['speed_kmh']['avg']} km/h
- Intake Air Temp     : avg={s['intake_temp']['avg']}°C
- MAF Airflow         : avg={s['maf_gs']['avg']} g/s
- Throttle Position   : avg={s['throttle_pct']['avg']}%
- Ambient Temperature : avg={s['ambient_temp']['avg']}°C
- Pedal Position D    : avg={s['pedal_d_pct']['avg']}%
- Pedal Position E    : avg={s['pedal_e_pct']['avg']}%

Please call all appropriate diagnostic tools to assess the engine health.
""".strip()


def send_with_retry(chat, message, label="message"):
    """Send a message with automatic retry on 429 rate limit errors."""
    max_retries = 5
    for attempt in range(max_retries):
        try:
            return chat.send_message(message)
        except Exception as e:
            error_str = str(e)
            if "429" in error_str and attempt < max_retries - 1:
                wait = 20 + (attempt * 10)
                print(f"    [Rate Limit] Waiting {wait}s before retry {attempt + 2}/{max_retries} ({label})...")
                time.sleep(wait)
            else:
                print(f"    [ERROR] Failed after {attempt + 1} attempts: {e}")
                raise


def run_diagnostic_agent(stats: dict) -> list[dict]:
    """
    Runs the agentic loop:
      1. Send stats + tool declarations to Gemini.
      2. Gemini responds with tool_call requests.
      3. We execute each tool locally.
      4. Return list of tool results for the report agent.
    """
    print("\n[Agent 2 — Diagnostic] Sending data to Gemini for tool selection...")

    genai.configure(api_key=GEMINI_API_KEY)

    # Convert our tool declarations to Gemini FunctionDeclaration objects
    tools = []
    for decl in TOOL_DECLARATIONS:
        fn = genai.protos.FunctionDeclaration(
            name=decl["name"],
            description=decl["description"],
            parameters=genai.protos.Schema(
                type=genai.protos.Type.OBJECT,
                properties={
                    k: genai.protos.Schema(
                        type=genai.protos.Type.NUMBER,
                        description=v["description"]
                    )
                    for k, v in decl["parameters"]["properties"].items()
                },
                required=decl["parameters"]["required"]
            )
        )
        tools.append(fn)

    gemini_tools = genai.protos.Tool(function_declarations=tools)

    model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        system_instruction=build_system_prompt(),
        tools=[gemini_tools]
    )

    chat = model.start_chat()

    # First message with retry
    response = send_with_retry(chat, build_user_prompt(stats), label="initial prompt")

    tool_results = []
    calls_made = 0

    # Agentic loop: keep processing until Gemini stops requesting tool calls
    while True:
        function_calls_in_response = []

        for part in response.parts:
            if hasattr(part, "function_call") and part.function_call.name:
                function_calls_in_response.append(part.function_call)

        if not function_calls_in_response:
            print(f"[Agent 2] Gemini made {calls_made} tool calls. Diagnostic phase complete.")
            break

        # Execute each tool Gemini requested
        function_responses = []
        for fc in function_calls_in_response:
            tool_name = fc.name
            tool_args = dict(fc.args)
            calls_made += 1

            print(f"[Agent 2] Calling tool: {tool_name}({tool_args})")

            if tool_name in TOOL_REGISTRY:
                result = TOOL_REGISTRY[tool_name](**tool_args)
            else:
                result = {"error": f"Unknown tool: {tool_name}"}

            tool_results.append(result)
            print(f"           → {result['severity']}: {result['message']}")

            function_responses.append(
                genai.protos.Part(
                    function_response=genai.protos.FunctionResponse(
                        name=tool_name,
                        response={"result": json.dumps(result)}
                    )
                )
            )

        # Send tool results back with retry
        response = send_with_retry(chat, function_responses, label="tool results")

    return tool_results


if __name__ == "__main__":
    dummy_stats = {
        "rows_analysed": 50,
        "coolant_temp":  {"avg": 95.0, "min": 88.0, "max": 102.0},
        "map_kpa":       {"avg": 101.0, "min": 95.0, "max": 104.0},
        "rpm":           {"avg": 900.0, "min": 735.0, "max": 1016.0},
        "speed_kmh":     {"avg": 3.5, "min": 0.0, "max": 7.0},
        "intake_temp":   {"avg": 31.0, "min": 28.0, "max": 33.0},
        "maf_gs":        {"avg": 8.0, "min": 6.77, "max": 8.8},
        "throttle_pct":  {"avg": 83.5, "min": 83.5, "max": 83.5},
        "ambient_temp":  {"avg": 22.0, "min": 21.0, "max": 22.0},
        "pedal_d_pct":   {"avg": 14.5, "min": 14.1, "max": 20.0},
        "pedal_e_pct":   {"avg": 14.9, "min": 14.5, "max": 18.0},
    }
    results = run_diagnostic_agent(dummy_stats)
    print("\nTool results:", results)