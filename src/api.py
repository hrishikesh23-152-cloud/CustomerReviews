from fastapi import FastAPI
from dotenv import load_dotenv
from pydantic import BaseModel
from google.genai import types
from google import genai

load_dotenv()
client = genai.Client()

app = FastAPI()

class Review(BaseModel):
    text:str

class ReviewResponse(BaseModel):
    label:str
    score:int
    theme:str

@app.post("/analyze_review")
def analyze(review:Review):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            "Analyze the following customer review and provide a summary of the feedback.\n"
            "label must be one of the following: positive, negative, neutral. \n",
            "score must be a number between 0 and 5. \n",
            "theme must be one of the following: product, service, delivery, pricing, other. \n",
            "the result must be in json format. like this : {label: 'positive', score: 5, theme: 'product'} \n",
            f"review: {review.text}\n",
        ],
        config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=ReviewResponse,
    )
    )
    return response.text
