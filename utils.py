import re

def preprocess_input(text: str) -> dict:
    """Analyze input text and extract key components."""
    if not text or not text.strip():
        return {"word_count": 0, "complexity": "none"}

    return {
        "word_count": len(text.split()),
        "has_conditions": bool(re.search(r'\b(if|when|while|until|greater|less|equal|above|below)\b', text.lower())),
        "has_actions": bool(re.search(r'\b(turn|start|stop|enable|disable|activate|deactivate|open|close)\b', text.lower())),
        "has_sensors": bool(re.search(r'\b(temperature|pressure|level|flow|sensor|input|feedback)\b', text.lower())),
        "has_actuators": bool(re.search(r'\b(motor|pump|valve|heater|output|actuator|drive)\b', text.lower())),
        "has_safety": bool(re.search(r'\b(emergency|stop|safety|interlock|fail|alarm)\b', text.lower())),
        "complexity": "high" if len(text.split()) > 50 else "medium" if len(text.split()) > 20 else "low"
    }

def validate_plc_requirements(text: str) -> dict:
    """Validate and categorize PLC requirements."""
    validation = {
        "is_valid": True,
        "warnings": [],
        "suggestions": [],
        "confidence": 0.0
    }

    if len(text.strip()) < 10:
        validation["is_valid"] = False
        validation["warnings"].append("Input too short for meaningful PLC logic")
        return validation

    safety_keywords = ["emergency", "stop", "safety", "interlock", "fail"]
    if not any(keyword in text.lower() for keyword in safety_keywords):
        validation["suggestions"].append("Consider adding safety interlocks")

    plc_terms = ["input", "output", "timer", "counter", "analog", "digital", "sensor", "actuator", "motor", "valve", "temperature", "pressure"]
    found_terms = sum(1 for term in plc_terms if term in text.lower())
    validation["confidence"] = min(found_terms / 5, 1.0)

    return validation

def extract_first_code_block(text: str) -> str | None:
    """Extract the first code block from markdown text."""
    if not text:
        return None
    m = re.search(r"``````", text, flags=re.DOTALL)
    if m:
        return m.group(1).strip()
    return None

def safe_agent_run(agent, prompt, operation_name="operation", retries=3):
    """Safely run an agent with error handling and retries."""
    for attempt in range(retries):
        try:
            response = agent.run(prompt)
            return {"result": getattr(response, "content", str(response)), "error": None}
        except Exception as e:
            if attempt < retries - 1:
                continue
            else:
                return {"result": None, "error": f"{operation_name} failed after {retries} attempts: {str(e)}"}
