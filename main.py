from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import json
import tiktoken
from typing import Dict, Any, Union

app = FastAPI(title="TOON Token Optimizer API")

# --- 1. Pydantic Models (Data Validation) ---
class ConvertRequest(BaseModel):
    json_data: str  # User sends JSON as a string

class ConvertResponse(BaseModel):
    toon_output: str
    json_tokens: int
    toon_tokens: int
    saved_tokens: int
    savings_percentage: float

# --- 2. Helper Logic (The Brains) ---
def count_tokens(text: str, model: str = "gpt-4") -> int:
    try:
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except Exception:
        return 0

def json_to_toon(json_input: Union[str, Dict, list]) -> str:
    """Converts standard JSON to TOON format."""
    try:
        # Normalize input to list of dicts
        data = json_input
        if isinstance(data, str):
            data = json.loads(data)
        
        root_name = "items"
        data_list = []

        if isinstance(data, dict):
            # Try to find the first list in the dict
            keys = list(data.keys())
            if keys and isinstance(data[keys[0]], list):
                root_name = keys[0]
                data_list = data[keys[0]]
            else:
                # It's a single object, wrap it
                root_name = "object"
                data_list = [data]
        elif isinstance(data, list):
            data_list = data
        else:
            return "Error: Unsupported JSON structure"

        if not data_list:
            return f"{root_name}[0]{{}}:"

        # Extract headers from the first item
        if not isinstance(data_list[0], dict):
             return "Error: List must contain objects (dictionaries)"
             
        headers = list(data_list[0].keys())
        header_str = ",".join(headers)
        
        # Build Header
        count = len(data_list)
        output = f"{root_name}[{count}]{{{header_str}}}:\n"
        
        # Build Rows
        rows = []
        for item in data_list:
            # Simple CSV-style joining. 
            # In a real prod app, you'd handle commas inside values properly.
            values = [str(item.get(key, "")) for key in headers]
            rows.append(",".join(values))
        
        output += "\n".join(rows)
        return output

    except Exception as e:
        return f"Conversion Error: {str(e)}"

# --- 3. API Endpoints ---

# Serve the Frontend
@app.get("/")
async def read_index():
    return FileResponse('static/index.html')

# The Calculation Endpoint
@app.post("/api/convert", response_model=ConvertResponse)
async def convert_json(request: ConvertRequest):
    try:
        # 1. Validate JSON
        try:
            parsed_json = json.loads(request.json_data)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON format")

        # 2. Convert
        toon_out = json_to_toon(parsed_json)
        
        # 3. Calculate Stats
        t_json = count_tokens(request.json_data)
        t_toon = count_tokens(toon_out)
        saved = t_json - t_toon
        percent = (saved / t_json * 100) if t_json > 0 else 0

        return {
            "toon_output": toon_out,
            "json_tokens": t_json,
            "toon_tokens": t_toon,
            "saved_tokens": saved,
            "savings_percentage": round(percent, 2)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount static folder for CSS/JS if needed later (keeping it simple for now)
app.mount("/static", StaticFiles(directory="static"), name="static")