from AskMyDocs.rag_prompt import build_message, SYSTEM_PROMPT, format_sources
from dotenv import load_dotenv
from google import genai

load_dotenv()

def gemini(system_prompt, message):
    client = genai.Client()
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=message,
        system_instruction=system_prompt,
    )
    result = interaction.output_text
    
    return result

