from dotenv import load_dotenv
from google import genai
from .pipeline import search, ask, gemini_with_retry
import json

JUDGE_PROMPT = """
Check the two answers if they mean the same
return "yes" if so, return "no" if not.
"""


load_dotenv()

with open("AskMyDocs/evals.json", "r", encoding="utf-8") as f:
    evals = json.load(f)

score = 0
correct_answers = 0
for i in range(len(evals)):
    question = evals[i]['question']  
    file = evals[i]['file']
    location = evals[i]['location']
    answer = evals[i]['answer']
    chunks = search(question)

    for chunk in chunks:
        if chunk['file'] == file and chunk['location'] == location:
            score += 1
            break
    result = ask(question)
    message = f"FIRST ONE:\n{result}\nSECOND ONE:\n{answer}"
    correct = gemini_with_retry(JUDGE_PROMPT, message)
    if correct.lower().strip().startswith('yes'):
        correct_answers += 1
    
        
print(f"Score: {score}/20")
print(f"Correct Answers: {correct_answers}/20")
    
