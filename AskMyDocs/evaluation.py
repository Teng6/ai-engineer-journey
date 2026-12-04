from dotenv import load_dotenv
from google import genai
from .pipeline import search, ask, load_all
import json

load_dotenv()

with open("AskMyDocs/evals.json", "r", encoding="utf-8") as f:
    evals = json.load(f)


 
