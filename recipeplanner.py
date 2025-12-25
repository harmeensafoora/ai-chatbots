from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import os, json
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv(override=True)
app = FastAPI()
 
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows your HTML file to connect
    allow_credentials=True,
    allow_methods=["*"],  # This MUST include "OPTIONS" and "POST"
    allow_headers=["*"],  # This allows the "Content-Type" header
)

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)

class RecipeRequest(BaseModel):
    ingredients: List[str]
    goal: str = "Healthy"

@app.post("/generate-recipe")
async def generate_recipe(request: RecipeRequest):
    ingredient_list = ", ".join(request.ingredients)
    
    system_prompt = """
    You are an AI Chef. The user will provide a list of ingredients.
    Suggest ONE recipe that uses them. Return ONLY a JSON object.
    {
      "recipe_name": "Name",
      "prep_time": "Time",
      "instructions": ["Step 1", "Step 2"],
      "nutrition_focus": "Based on goal",
      "calories": "Estimated kcal"
    }
    """

    try:
        response = client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
            response_format={ "type": "json_object" },
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Ingredients: {ingredient_list}. Goal: {request.goal}"}
            ],
            temperature=0.7
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
# python -m venv venv
# venv/scripts/activate
# uvicorn recipeplanner:app --reload