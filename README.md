
```markdown
# Engine Diagnostic AI Agent

An agentic AI pipeline that reads OBD-II engine sensor data from a CSV file
and produces a structured plain-text diagnostic report using Google Gemini.

---

## Pipeline Overview

```
Agent 1 (Ingestion) → Agent 2 (Diagnostic) → Agent 3 (Report)
```

| Agent   | File                   | Role                                                      |
|---------|------------------------|-----------------------------------------------------------|
| Agent 1 | engine_data_agent.py   | Reads CSV, computes stats (avg, min, max) per sensor      |
| Agent 2 | diagnostic_agent.py    | Uses Gemini function calling to run diagnostic checks     |
| Agent 3 | report_agent.py        | Generates a structured plain-text diagnostic report       |

---

## Diagnostic Tools (Agent 2)

Agent 2 selects and calls these tools via Gemini function calling:

| Tool                           | Checks                                                      |
|--------------------------------|-------------------------------------------------------------|
| check_temperature_risk         | Coolant temp for overheating or thermal stress              |
| check_rpm_stability            | RPM for stall events, over-revving, or instability          |
| check_maf_throttle_correlation | MAF airflow vs throttle position for vacuum leaks           |
| check_intake_conditions        | Intake air temp and manifold pressure for combustion health |
| check_accelerator_pedal        | Dual pedal sensors for safety fault detection               |

---

## Sensors Monitored

| Sensor                       | Unit |
|------------------------------|------|
| Engine Coolant Temperature   | °C   |
| Intake Manifold Pressure     | kPa  |
| Engine RPM                   | RPM  |
| Vehicle Speed                | km/h |
| Intake Air Temperature       | °C   |
| MAF Air Flow Rate            | g/s  |
| Absolute Throttle Position   | %    |
| Ambient Air Temperature      | °C   |
| Accelerator Pedal Position D | %    |
| Accelerator Pedal Position E | %    |

---

## Project Structure

```
engineSimulation/
├── main.py                  # Orchestrates all three agents
├── engine_data_agent.py     # Agent 1 — CSV ingestion and stats
├── diagnostic_agent.py      # Agent 2 — Gemini tool selection
├── report_agent.py          # Agent 3 — Report generation
├── agent_tools.py           # Tool functions and Gemini declarations
├── finalEngineData.csv      # OBD-II engine sensor dataset
├── .env                     # API keys (not pushed)
├── .gitignore
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/engine-diagnostic-ai.git
cd engine-diagnostic-ai
```

### 2. Install dependencies

```bash
pip install google-generativeai python-dotenv
```

### 3. Create a `.env` file in the project root

```
GEMINI_API_KEY_AGENT2=your_gemini_key_here
GEMINI_API_KEY_AGENT3=your_gemini_key_here
```

Get your API keys at: https://aistudio.google.com

### 4. Add your CSV file

Place your OBD-II dataset in the project root and name it `finalEngineData.csv`.

---

## Usage

### Basic run (first 50 rows)

```bash
python main.py
```

### Custom window and start row

```bash
python main.py --file finalEngineData.csv --window 50 --start_row 100
```

### Arguments

| Argument    | Default             | Description                      |
|-------------|---------------------|----------------------------------|
| --file      | finalEngineData.csv | Path to the engine CSV dataset   |
| --window    | 50                  | Number of rows to analyse        |
| --start_row | 0                   | Row offset to start reading from |

Pass `--start_row -1` to automatically analyse the last 50 rows of the file.

---

## Output

Each run prints a formatted report to the terminal and saves it as a `.txt` file:

```
report_row0_20260413_193143.txt
```

### Report Sections

```
1. OVERALL ASSESSMENT
2. CRITICAL/HIGH FINDINGS
3. MEDIUM/LOW OBSERVATIONS
4. RECOMMENDED ACTIONS
5. PROGNOSIS
```

---

## Rate Limiting

This project uses the Gemini free tier (5 requests per minute).
Automatic retry logic is built in — if the limit is hit, the agent
waits and retries up to 5 times before failing.

---

## Notes

- Report `.txt` files are excluded from the repo via `.gitignore`
- Never commit your `.env` file or hardcode API keys in source files
```