from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import AzureOpenAI
from dotenv import load_dotenv
import os

load_dotenv(override=True)

app = FastAPI(title="Policy Vibe-Checker 2.0")
 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)

@app.get("/ask")
def ask(q: str = Query(..., min_length=10)):
    # We moved the spicy prompt here
    system_prompt = (
        "You are a 'Policy Vibe-Checker.' Analyze T&Cs. "
        "Use 🚩 RED FLAG for risks, ✅ GREEN FLAG for user benefits, and ☕ THE TEA for neutral facts. "
        "Keep it Gen-Z: short, punchy, and honest. "
        "Each point: [Flag] [1-sentence explanation] | [Who wins]. "
        "End with a 'TL;DR VERDICT'."
    )

    try:
        response = client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Analyze this policy text: {q}"}
            ],
            temperature=0.5, # Slightly higher for more creative/natural slang
            max_tokens=500
        )
        
        analysis = response.choices[0].message.content.strip()
        
        return {
            "status": "success",
            "analysis": analysis,
            "raw_input_length": len(q)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        # python -m venv venv
# venv/scripts/activate
# uvicorn policyanalyzer:app --reload