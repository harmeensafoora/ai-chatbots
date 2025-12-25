import os, base64, json
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv(override=True)
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # This allows the browser to bypass the security block
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)

@app.post("/diagnose")
async def diagnose_plant(file: UploadFile = File(...)):
    try:
        image_bytes = await file.read()
        base64_image = base64.b64encode(image_bytes).decode('utf-8')
 
        system_prompt = """
        You are a Master Botanist. Analyze the plant image and return ONLY a JSON object.
        JSON Structure:
        {
          "species": "Plant Name (Latin Name)",
          "diagnosis": "What is wrong with the plant",
          "confidence": 95,
          "rationale": "Key visual evidence observed",
          "prescription": ["Step 1", "Step 2", "Step 3"]
        }
        """

        response = client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            response_format={ "type": "json_object" },
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": [
                    {"type": "text", "text": "Diagnose this plant."},
                    {"type": "image_url", "image_url": {"url": f"data:{file.content_type};base64,{base64_image}"}}
                ]}
            ],
            temperature=0.1
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
# python -m venv venv
# venv/scripts/activate
# uvicorn plantdoctor:app --reload