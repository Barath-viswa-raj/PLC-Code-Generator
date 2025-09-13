from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from handlers import (
    handle_generate_code,
    handle_generate_flowchart,
    handle_generate_hmi,
    handle_validate_and_simulate,
    export_complete_project
)

app = FastAPI()

# Enable CORS so frontend on localhost:3000 can call this
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/generate-code")
async def generate_code(request: Request):
    data = await request.json()
    nl_input = data.get("nl_input")
    multilingual = data.get("multilingual", True)
    use_rag = data.get("use_rag", True)
    result = handle_generate_code(nl_input, multilingual=multilingual, use_rag=use_rag)
    return result

@app.post("/generate-flowchart")
async def generate_flowchart(request: Request):
    data = await request.json()
    nl_input = data.get("nl_input")
    use_rag = data.get("use_rag", True)
    result = handle_generate_flowchart(nl_input, use_rag=use_rag)
    return result

@app.post("/generate-hmi")
async def generate_hmi(request: Request):
    data = await request.json()
    nl_input = data.get("nl_input")
    use_rag = data.get("use_rag", True)
    result = handle_generate_hmi(nl_input, use_rag=use_rag)
    return result

@app.post("/validate-simulate")
async def validate_simulate(request: Request):
    data = await request.json()
    code = data.get("code")
    prompt = data.get("prompt", "")
    result = handle_validate_and_simulate(code, prompt)
    return result

@app.post("/export")
async def export(request: Request):
    data = await request.json()
    result = export_complete_project(
        code=data.get("code"),
        flowchart=data.get("flowchart"),
        hmi=data.get("hmi"),
        validation=data.get("validation"),
        simulation=data.get("simulation"),
    )
    # Returning a download here may need StreamingResponse; this is just a pattern!
    return result
