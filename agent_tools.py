# agent_tools.py
# Tool functions that the Diagnostic Agent (Gemini) can call via function calling.

def check_temperature_risk(avg_temp: float, max_temp: float) -> dict:
    """Checks coolant temperature for overheating risk."""
    if max_temp > 110:
        severity = "CRITICAL"
        message = f"Max coolant temp {max_temp:.1f}°C exceeds safe limit (110°C). Immediate shutdown risk."
    elif avg_temp > 100:
        severity = "HIGH"
        message = f"Average coolant temp {avg_temp:.1f}°C is dangerously high. Risk of engine damage."
    elif avg_temp > 90:
        severity = "MEDIUM"
        message = f"Average coolant temp {avg_temp:.1f}°C is elevated. Monitor closely."
    else:
        severity = "LOW"
        message = f"Coolant temperature {avg_temp:.1f}°C is within normal operating range."
    return {"sensor": "Coolant Temperature", "severity": severity, "message": message}


def check_rpm_stability(avg_rpm: float, max_rpm: float, min_rpm: float) -> dict:
    """Checks RPM for instability, stalling, or over-revving."""
    rpm_range = max_rpm - min_rpm
    if max_rpm > 6000:
        severity = "HIGH"
        message = f"Over-rev detected. Max RPM {max_rpm:.0f} exceeds safe limit."
    elif min_rpm < 500 and avg_rpm > 800:
        severity = "HIGH"
        message = f"Possible stall event. Min RPM dropped to {min_rpm:.0f} during operation."
    elif rpm_range > 3000:
        severity = "MEDIUM"
        message = f"High RPM variance ({rpm_range:.0f} RPM swing). Possible erratic driving or misfire."
    else:
        severity = "LOW"
        message = f"RPM stable. Average {avg_rpm:.0f} RPM, range {rpm_range:.0f}."
    return {"sensor": "Engine RPM", "severity": severity, "message": message}


def check_maf_throttle_correlation(avg_maf: float, avg_throttle: float) -> dict:
    """Checks if MAF sensor reading correlates with throttle position."""
    # At idle (~0% throttle), MAF should be low (~2-5 g/s)
    # At high throttle, MAF should be proportionally high
    expected_maf = 2.0 + (avg_throttle / 100) * 30  # rough linear model
    deviation = abs(avg_maf - expected_maf)

    if deviation > 10:
        severity = "HIGH"
        message = (f"MAF/Throttle mismatch. Throttle {avg_throttle:.1f}%, "
                   f"MAF {avg_maf:.2f} g/s but expected ~{expected_maf:.1f} g/s. "
                   f"Possible vacuum leak or dirty MAF sensor.")
    elif deviation > 5:
        severity = "MEDIUM"
        message = (f"Mild MAF/Throttle discrepancy. Throttle {avg_throttle:.1f}%, "
                   f"MAF {avg_maf:.2f} g/s. Consider MAF cleaning.")
    else:
        severity = "LOW"
        message = f"MAF and throttle correlation normal. MAF: {avg_maf:.2f} g/s at {avg_throttle:.1f}% throttle."
    return {"sensor": "MAF / Throttle", "severity": severity, "message": message}


def check_intake_conditions(avg_intake_temp: float, avg_map: float) -> dict:
    """Checks intake air temperature and manifold pressure for combustion health."""
    issues = []
    severity = "LOW"

    if avg_intake_temp > 45:
        issues.append(f"High intake air temp ({avg_intake_temp:.1f}°C) reduces air density and power.")
        severity = "MEDIUM"
    if avg_map > 101:
        issues.append(f"MAP {avg_map:.1f} kPa exceeds atmospheric — possible boost or sensor fault.")
        severity = "HIGH"
    elif avg_map < 20:
        issues.append(f"Very low MAP ({avg_map:.1f} kPa) — possible vacuum leak or sensor fault.")
        severity = "HIGH"

    message = " | ".join(issues) if issues else (
        f"Intake conditions normal. Air temp {avg_intake_temp:.1f}°C, MAP {avg_map:.1f} kPa.")
    return {"sensor": "Intake / MAP", "severity": severity, "message": message}


def check_accelerator_pedal(avg_pedal_d: float, avg_pedal_e: float) -> dict:
    """Checks dual accelerator pedal sensors for agreement (safety check)."""
    discrepancy = abs(avg_pedal_d - avg_pedal_e)
    if discrepancy > 10:
        severity = "HIGH"
        message = (f"Accelerator pedal sensor mismatch: D={avg_pedal_d:.1f}%, E={avg_pedal_e:.1f}%. "
                   f"Discrepancy of {discrepancy:.1f}% — possible sensor fault or throttle-by-wire issue.")
    elif discrepancy > 5:
        severity = "MEDIUM"
        message = f"Mild pedal sensor discrepancy: D={avg_pedal_d:.1f}%, E={avg_pedal_e:.1f}%."
    else:
        severity = "LOW"
        message = f"Pedal sensors agree. D={avg_pedal_d:.1f}%, E={avg_pedal_e:.1f}%."
    return {"sensor": "Accelerator Pedal", "severity": severity, "message": message}


# Registry used by the diagnostic agent to dispatch tool calls
TOOL_REGISTRY = {
    "check_temperature_risk": check_temperature_risk,
    "check_rpm_stability": check_rpm_stability,
    "check_maf_throttle_correlation": check_maf_throttle_correlation,
    "check_intake_conditions": check_intake_conditions,
    "check_accelerator_pedal": check_accelerator_pedal,
}

# Gemini function declarations (passed to the API)
TOOL_DECLARATIONS = [
    {
        "name": "check_temperature_risk",
        "description": "Evaluates engine coolant temperature for overheating or thermal stress.",
        "parameters": {
            "type": "object",
            "properties": {
                "avg_temp": {"type": "number", "description": "Average coolant temperature in °C"},
                "max_temp": {"type": "number", "description": "Maximum coolant temperature in °C"},
            },
            "required": ["avg_temp", "max_temp"]
        }
    },
    {
        "name": "check_rpm_stability",
        "description": "Evaluates engine RPM for stall events, over-revving, or instability.",
        "parameters": {
            "type": "object",
            "properties": {
                "avg_rpm": {"type": "number", "description": "Average RPM"},
                "max_rpm": {"type": "number", "description": "Maximum RPM"},
                "min_rpm": {"type": "number", "description": "Minimum RPM"},
            },
            "required": ["avg_rpm", "max_rpm", "min_rpm"]
        }
    },
    {
        "name": "check_maf_throttle_correlation",
        "description": "Checks if MAF airflow sensor reading is consistent with throttle position.",
        "parameters": {
            "type": "object",
            "properties": {
                "avg_maf": {"type": "number", "description": "Average MAF reading in g/s"},
                "avg_throttle": {"type": "number", "description": "Average throttle position in %"},
            },
            "required": ["avg_maf", "avg_throttle"]
        }
    },
    {
        "name": "check_intake_conditions",
        "description": "Evaluates intake air temperature and manifold absolute pressure for combustion health.",
        "parameters": {
            "type": "object",
            "properties": {
                "avg_intake_temp": {"type": "number", "description": "Average intake air temperature in °C"},
                "avg_map": {"type": "number", "description": "Average manifold absolute pressure in kPa"},
            },
            "required": ["avg_intake_temp", "avg_map"]
        }
    },
    {
        "name": "check_accelerator_pedal",
        "description": "Checks dual accelerator pedal position sensors for disagreement (safety fault detection).",
        "parameters": {
            "type": "object",
            "properties": {
                "avg_pedal_d": {"type": "number", "description": "Average pedal position D in %"},
                "avg_pedal_e": {"type": "number", "description": "Average pedal position E in %"},
            },
            "required": ["avg_pedal_d", "avg_pedal_e"]
        }
    },
]