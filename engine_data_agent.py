# engine_data_agent.py
import csv
import os

CSV_FILE = "finalEngineData.csv"
WINDOW_SIZE = 50 

def load_engine_data(filepath: str, window: int, offset: int = 0) -> list[dict]:
    """Reads a specific window of rows starting from 'offset' (-1 means last 'window' rows)."""
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"Dataset not found: {filepath}")

    # NEW LOGIC: If offset is -1, calculate the starting row for the end of the file
    if offset == -1:
        with open(filepath, "r", encoding="utf-8-sig") as f:
            # Count all lines and subtract 1 for the header row
            total_data_rows = sum(1 for _ in f) - 1 
        
        # Calculate the new offset (ensure it doesn't drop below 0 if the file is very small)
        offset = max(0, total_data_rows - window)
        print(f"[Data Ingestion] Auto-detected {total_data_rows} total rows. Jumping to row {offset}...")

    rows = []
    with open(filepath, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        
        # Skip rows until we reach the starting point (offset)
        for _ in range(offset):
            try:
                next(reader)
            except StopIteration:
                break 

        # Collect the next 'window' number of rows
        for _ in range(window):
            try:
                rows.append(next(reader))
            except StopIteration:
                break
                
    if not rows:
        raise ValueError(f"No data found at row {offset} with window {window}.")

    return rows

def compute_stats(rows: list[dict]) -> dict:
    """Computes averages, min, and max for the selected rows."""
    def safe_floats(key):
        vals = []
        for r in rows:
            try:
                v = r.get(key, "").strip()
                if v:
                    vals.append(float(v))
            except (ValueError, AttributeError):
                pass
        return vals

    # Mapping based on your provided CSV fields
    cols = {
        "coolant": "Engine Coolant Temperature [Ã‚Â°C]",
        "map":     "Intake Manifold Absolute Pressure [kPa]",
        "rpm":     "Engine RPM [RPM]",
        "speed":   "Vehicle Speed Sensor [km/h]",
        "iat":     "Intake Air Temperature [Ã‚Â°C]",
        "maf":     "Air Flow Rate from Mass Flow Sensor [g/s]",
        "throttle":"Absolute Throttle Position [%]",
        "ambient": "Ambient Air Temperature [Ã‚Â°C]",
        "pedal_d": "Accelerator Pedal Position D [%]",
        "pedal_e": "Accelerator Pedal Position E [%]"
    }

    def stats(key):
        vals = safe_floats(cols[key])
        if not vals:
            return {"avg": 0.0, "min": 0.0, "max": 0.0}
        return {
            "avg": round(sum(vals) / len(vals), 2),
            "min": round(min(vals), 2),
            "max": round(max(vals), 2),
        }

    return {
        "rows_analysed": len(rows),
        "coolant_temp":  stats("coolant"),
        "map_kpa":       stats("map"),
        "rpm":           stats("rpm"),
        "speed_kmh":     stats("speed"),
        "intake_temp":   stats("iat"),
        "maf_gs":        stats("maf"),
        "throttle_pct":  stats("throttle"),
        "ambient_temp":  stats("ambient"),
        "pedal_d_pct":   stats("pedal_d"),
        "pedal_e_pct":   stats("pedal_e"),
    }

def run_ingestion_agent(filepath: str = CSV_FILE, window: int = WINDOW_SIZE, offset: int = 0) -> dict:
    """Entry point for Agent 1. Now accepts 'offset'."""
    print(f"[Agent 1] Analyzing {window} rows starting from row {offset}...")
    rows = load_engine_data(filepath, window, offset)
    return compute_stats(rows)