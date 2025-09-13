import textwrap
import io
import zipfile
from kb_loader import compose_rag_context
from utils import (
    preprocess_input, validate_plc_requirements, safe_agent_run,
    extract_first_code_block
)
from agents import (
    make_language_agent, make_clarification_agent, make_enhanced_code_agent,
    make_enhanced_flow_agent, make_hmi_agent, make_validation_agent,
    make_simulation_agent
)

def ensure_string(val):
    """Utility to safely extract a string from agent responses."""
    if isinstance(val, dict):
        for k in ["result", "text", "output", "content"]:
            if k in val and isinstance(val[k], str):
                return val[k]
        return ""
    return val or ""

def handle_generate_code(prompt, multilingual=True, use_rag=True):
    result = {
        "warnings": [],
        "suggestions": [],
        "info": [],
        "success": False,
        "clarification_needed": False
    }
    prompt = ensure_string(prompt)
    if not prompt.strip():
        result["warnings"].append("Please enter some control logic.")
        return result

    validation = validate_plc_requirements(prompt)
    if not validation.get("is_valid", False):
        result["warnings"].extend(validation.get("warnings", []))
        return result
    result["suggestions"].extend(validation.get("suggestions", []))

    normalized = prompt
    if multilingual:
        lang_agent = make_language_agent()
        normalized = ensure_string(safe_agent_run(lang_agent, prompt, "Language normalization"))

    analysis = ensure_string(preprocess_input(normalized))
    clarification_agent = make_clarification_agent()
    context_prompt = f"User input: {normalized}\n\nInput analysis: {analysis}"
    clarification_response = ensure_string(safe_agent_run(clarification_agent, context_prompt, "Requirements analysis"))

    clar_resp = clarification_response.lower().strip()

    # 1. Proceed if agent says requirements are clear
    if ("clear" in clar_resp and "input" in clar_resp) or ("all requirements are specified" in clar_resp):
        pass

    # 2. If the agent keeps asking about standard/commonly-missing details, supply a default and proceed
    elif any(x in clar_resp for x in [
        "power cycle", "system reset", "after a power loss", "motorrelay behave", "seal-in contact"
    ]):
        normalized += (
            "\n\nASSUMPTION: After a power cycle or reset, the motor will remain OFF until the start button is pressed again (manual restart required)."
        )
        result["info"].append(
            "Assuming: After power cycle or reset, all outputs are off until manually restarted unless specified otherwise."
        )

    # 3. If agent raises other clarifications, return them to the user
    else:
        result["clarification_needed"] = True
        result["clarification_question"] = clarification_response
        return result

    agent = make_enhanced_code_agent()
    enhanced_prompt = normalized
    rag_block = ensure_string(compose_rag_context(normalized)) if use_rag else ""
    if rag_block:
        enhanced_prompt += "\n\nReference Context (from KB):\n" + rag_block
    response = ensure_string(safe_agent_run(agent, enhanced_prompt, "Code generation"))
    code_only = extract_first_code_block(response) or response
    result["success"] = True
    result["generated_code"] = code_only
    result["info"].append("Code generated successfully!")
    return result

def handle_generate_flowchart(prompt, use_rag=True):
    result = {"warnings": [], "success": False}
    prompt = ensure_string(prompt)
    if not prompt.strip():
        result["warnings"].append("Please enter some control logic.")
        return result
    agent = make_enhanced_flow_agent()
    enhanced_prompt = prompt
    rag_block = ensure_string(compose_rag_context(prompt)) if use_rag else ""
    if rag_block:
        enhanced_prompt += "\n\nReference Context (from KB):\n" + rag_block
    response = ensure_string(safe_agent_run(agent, enhanced_prompt, "Flowchart generation"))
    result["success"] = True
    result["generated_flowchart"] = response
    return result

def handle_generate_hmi(prompt, use_rag=True):
    result = {"warnings": [], "success": False}
    prompt = ensure_string(prompt)
    if not prompt.strip():
        result["warnings"].append("Please enter some control logic.")
        return result
    agent = make_hmi_agent()
    enhanced_prompt = prompt
    rag_block = ensure_string(compose_rag_context(prompt)) if use_rag else ""
    if rag_block:
        enhanced_prompt += "\n\nReference Context (from KB):\n" + rag_block
    response = ensure_string(safe_agent_run(agent, enhanced_prompt, "HMI generation"))
    html_block = extract_first_code_block(response)
    result["success"] = True
    result["generated_hmi"] = html_block or "<div>HMI generation failed.</div>"
    return result

def handle_validate_and_simulate(code, prompt=""):
    result = {"warnings": [], "success": False}
    code = ensure_string(code)
    prompt = ensure_string(prompt)
    if not code.strip():
        result["warnings"].append("Please generate code first!")
        return result
    validation_agent = make_validation_agent()
    validation_response = ensure_string(safe_agent_run(validation_agent, code, "Code validation"))
    sim_agent = make_simulation_agent()
    sim_prompt = textwrap.dedent(f"""
        Requirements (for context): {prompt}
        Code under test:
        ```
        {code}
        ```
        Create a comprehensive table of test scenarios including normal operation, edge cases, and failure modes.
    """)
    simulation_response = ensure_string(safe_agent_run(sim_agent, sim_prompt, "Logic simulation"))
    result["validation_report"] = validation_response
    result["simulation_report"] = simulation_response
    result["success"] = True
    return result

def export_complete_project(code=None, flowchart=None, hmi=None, validation=None, simulation=None):
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
        if code:
            zip_file.writestr("plc_code.st", code)
        if flowchart:
            zip_file.writestr("flowchart.md", flowchart)
        if hmi:
            zip_file.writestr("hmi_mockup.html", hmi)
        if validation:
            zip_file.writestr("validation_report.md", validation)
        if simulation:
            zip_file.writestr("simulation_report.md", simulation)
    zip_buffer.seek(0)
    return zip_buffer.getvalue()
