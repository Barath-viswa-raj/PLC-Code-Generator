import inspect
if not hasattr(inspect, 'getargspec'):
    inspect.getargspec = inspect.getfullargspec

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from handlers import (
    handle_generate_code, handle_generate_flowchart,
    handle_generate_hmi, handle_validate_and_simulate
)

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
     allow_origins=["http://localhost:3000", "http://localhost:8000", "http://127.0.0.1:3000","http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/generate-code")
async def generate_code(request: Request):
    try:
        body = await request.json()
    except Exception:
        return {"success": False, "error": "Invalid or empty JSON"}
    nl_input = body.get("nl_input")
    multilingual = body.get("multilingual", True)
    use_rag = body.get("use_rag", True)
    result = handle_generate_code(nl_input, multilingual, use_rag)
    return result

@app.post("/generate-flowchart")
async def generate_flowchart(request: Request):
    body = await request.json()
    nl_input = body.get("nl_input")
    use_rag = body.get("use_rag", True)
    result = handle_generate_flowchart(nl_input, use_rag)
    return result

@app.post("/generate-hmi")
async def generate_hmi(request: Request):
    body = await request.json()
    nl_input = body.get("nl_input")
    use_rag = body.get("use_rag", True)
    result = handle_generate_hmi(nl_input, use_rag)
    return result

@app.post("/validate-simulate")
async def validate_simulate(request: Request):
    body = await request.json()
    code = body.get("code")
    prompt = body.get("prompt", "")
    result = handle_validate_and_simulate(code, prompt)
    return result

@app.get("/")
def root():
    return {"message": "Backend running!"}
