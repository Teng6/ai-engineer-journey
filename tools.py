from datetime import datetime
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

calculator_schema = {
    "type": "function",
    "name": "calculator",
    "description": "Does math on two numbers",
    "parameters": {
        "type": "object",
        "properties": {
            "a": {"type": "number"},
            "b": {"type": "number"},
            "op": {"type": "string", "enum": ["+", "-", "*", "/"]},
        },
        "required": ["a", "b", "op"],
    },
}

time_schema = {
    "type": "function",
    "name": "get_time",
    "description": "Get the current time",
    "parameters": {
        "type": "object", "properties": {},
    }
}

def calculator(a, b, op):
    if op == "+":
        return a + b
    elif op == "-":
        return a - b
    elif op == "*":
        return a * b
    elif op == "/":
        if b == 0:
            raise ValueError("You cannot divide by 0")
        return a / b
    else:
        raise ValueError("Unknown")

def get_time():
    return str(datetime.now())

user_input = input("Ask: ")

interaction = client.interactions.create( 
    model="gemini-2.5-flash",
    input=user_input,
    tools=[calculator_schema, time_schema],
)

MAX_ATTEMPTS = 5
previous_id = interaction.id
current = interaction
count = 0
for attempt in range(MAX_ATTEMPTS):
    calls = [s for s in current.steps if s.type == "function_call"]
    
    if not calls:
        print(current.output_text)
        print(count)
        break
    
    count += len(calls)
    results = []
    for step in calls:
        try:
            if step.name == "calculator":
                result = calculator(**step.arguments)
            elif step.name == "get_time":
                result = get_time(**step.arguments)
            else:
                result = "Unknown tool"
        except Exception as e:
            result = f"Error: {e}"
        
        results.append({
            "type": "function_result",
            "name": step.name,
            "call_id": step.id,
            "result": [{ "type": "text", "text": str(result)}]
        })
        print(f"Tool: {step.name}/{step.arguments}")
        
    current = client.interactions.create(
        model="gemini-2.5-flash",
        tools=[calculator_schema, time_schema],
        previous_interaction_id=previous_id,
        input=results,
    )
    previous_id = current.id
    
else:
    print("Too many attempts")