from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import shutil
import os
import base64
import tempfile
from pathlib import Path
from converter import convert_file

app = FastAPI(title="File Conversion API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/convert")
async def convert_document(
    file: UploadFile = File(...),
    target_format: str = Form(...)
):
    temp_dir = tempfile.mkdtemp()
    try:
        # Save uploaded file
        input_path = os.path.join(temp_dir, file.filename)
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Perform conversion
        output_path = await convert_file(input_path, target_format, temp_dir)
        
        # Read output file and encode to base64
        with open(output_path, "rb") as f:
            file_content = f.read()
            base64_content = base64.b64encode(file_content).decode('utf-8')
            
        # Determine media type (simple/guess)
        # Should probably return the filename or ext too so client knows
        
        return {
            "status": "success",
            "base64_data": base64_content,
            "filename": os.path.basename(output_path),
            "original_filename": file.filename,
            "target_format": target_format
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        # Cleanup
        shutil.rmtree(temp_dir, ignore_errors=True)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
