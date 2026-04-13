# main.py
import argparse
from datetime import datetime
from engine_data_agent import run_ingestion_agent
from diagnostic_agent  import run_diagnostic_agent
from report_agent      import run_report_agent

BORDER     = "=" * 60
THIN_LINE  = "-" * 60

def print_header():
    print(f"\n{BORDER}")
    print("        ENGINE DIAGNOSTIC AI AGENT")
    print(f"        Version  : Single Analysis Mode")
    print(f"        Run Time : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{BORDER}")

def print_section(title: str):
    print(f"\n{THIN_LINE}")
    print(f"   {title}")
    print(f"{THIN_LINE}")

def print_footer(filename: str):
    print(f"\n{BORDER}")
    print("   ANALYSIS COMPLETE")
    print(f"   Report saved to : {filename}")
    print(f"{BORDER}\n")

def main():
    parser = argparse.ArgumentParser(description="AI Engine Diagnostic Agent - Single Run Mode")
    parser.add_argument("--file",      default="finalEngineData.csv", help="Path to the engine CSV dataset")
    parser.add_argument("--window",    default=50,  type=int,         help="Number of rows to analyse")
    parser.add_argument("--start_row", default=0,   type=int,         help="Row number to start reading from")
    args = parser.parse_args()

    print_header()

    print(f"\n   Target File  : {args.file}")
    print(f"   Row Range    : {args.start_row}  →  {args.start_row + args.window}")
    print(f"   Window Size  : {args.window} rows")
    print(f"{THIN_LINE}")

    try:
        # ── Agent 1: Ingest Data ──
        print_section("STEP 1 OF 3   DATA INGESTION")
        stats = run_ingestion_agent(filepath=args.file, window=args.window, offset=args.start_row)
        print(f"   [OK] Ingested {stats['rows_analysed']} rows successfully.")

        # ── Agent 2: Diagnostic Tool Selection ──
        print_section("STEP 2 OF 3   DIAGNOSTIC ANALYSIS")
        tool_results = run_diagnostic_agent(stats)

        if not tool_results:
            print("\n   [WARN] No diagnostic results returned. Exiting.")
            return

        # Count severities for summary
        severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for r in tool_results:
            sev = r.get("severity", "LOW")
            if sev in severity_counts:
                severity_counts[sev] += 1

        print(f"\n   Findings Summary:")
        print(f"     CRITICAL : {severity_counts['CRITICAL']}")
        print(f"     HIGH     : {severity_counts['HIGH']}")
        print(f"     MEDIUM   : {severity_counts['MEDIUM']}")
        print(f"     LOW      : {severity_counts['LOW']}")

        # ── Agent 3: Generate Report ──
        print_section("STEP 3 OF 3   REPORT GENERATION")
        report = run_report_agent(tool_results, stats)

        # ── Print Report ──
        print(f"\n{BORDER}")
        print(f"   DIAGNOSTIC REPORT   (Rows {args.start_row} – {args.start_row + args.window})")
        print(f"{BORDER}")
        print(report)

        # ── Save to File ──
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename  = f"report_row{args.start_row}_{timestamp}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"ENGINE DIAGNOSTIC REPORT\n")
            f.write(f"Run Time  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Row Range : {args.start_row} to {args.start_row + args.window}\n")
            f.write(f"{'=' * 60}\n\n")
            f.write(report)

        print_footer(filename)

    except Exception as e:
        print(f"\n{BORDER}")
        print(f"   [ERROR] Something went wrong:")
        print(f"   {e}")
        print(f"{BORDER}\n")

if __name__ == "__main__":
    main()