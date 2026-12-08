import os, requests, sqlite3
from datetime import datetime
from google import genai
from dotenv import load_dotenv

load_dotenv()


file_reader = {
    "type": "function",
    "name": "read_file",
    "description": "Reads a file from disk and returns its contents. Use when the user asks about a file or its contents",
    "parameters": {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "File path",
            }
        },
        "required": ["path"]
    }
}

api_call = {
    "type": "function",
    "name": "call_api",
    "description": "Sends a GET request to a web address and returns the reply text. Use when the user asks for a data from a URL",    
    "parameters": {
        "type": "object",
        "properties": {
            "url": {
                "type": "string",
                "description": "Url address",
            },
        },
        "required": ["url"]
    }
}

db_query = {
    'type': 'function',
    'name': 'query_db',
    'description': 'Runs a read-only SQL SELECT query on the database and returns the rows.',
    'parameters': {
        'type': 'object',
        'properties': {
            'sql': {
                'type': 'string',
                'description':'A SQL SELECT query.'
            },
        },
        'required': ['sql']
    }
}

calculator_tool = {
    'type': 'function',
    'name': 'calculator',
    'description': 'Does math on two numbers. Use for any calculation.',
    'parameters': {
        'type': 'object',
        'properties': {
            'a': {
                'type': 'number',
                'description': 'First number.'
            },
            'b': {
                'type': 'number',
                'description': 'Second number.'
            },
            'operation': {
                'type': 'string',
                'enum': ['add', 'subtract', 'multiply', 'divide'],
                'description': 'the math to do.'
            }
        },
        'required': ['a', 'b', 'operation']
    }
}

time_tool = {
    'type': 'function',
    'name': 'get_time',
    'description': 'Get the current time and date.',
    'parameters': {
        'type': 'object',
        'properties': {},
    }
}

def read_file(path):
    ALLOWED_DIR = os.path.abspath('notes')
    full_path = os.path.abspath(path)
    if not full_path.startswith(ALLOWED_DIR + os.sep):
        return "Only files inside the notes folder are allowed"
    if not full_path.endswith('.md'):
        return "Only MD files are allowed"
    try:
        with open(full_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "File not found."

def call_api(url):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return f"Error: {response.status_code}"
        
        return response.text[:2000]
    except requests.RequestException:
        return "Error: could not reach the address."

def query_db(sql):
    if not sql.strip().lower().startswith('select'):
        return "Error: only SELECT queries are allowed"
    
    try:
        conn = sqlite3.connect("test.db")
        cursor = conn.cursor()

        cursor.execute(sql)
        rows = cursor.fetchall()
        conn.close()

        return str(rows[:20])
    except sqlite3.Error as e:
        return f"Error: {e}"
    
def calculator(a, b, operation):
    if operation == 'add' or operation == '+':
        return a + b
    elif operation == 'subtract' or operation == '-':
        return a - b
    elif operation == 'multiply' or operation == '*':
        return a * b
    elif operation == 'divide' or operation == '/':
        if b == 0:
            raise ZeroDivisionError("cannot divide by zero")
        return a / b
    else:
        raise ValueError("Unknown operation.")

def get_time():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

TOOLS = [file_reader, api_call, db_query, calculator_tool, time_tool]

def memory():
    
    client = genai.Client()
    previous_id = None
    count = 0
    while True:
        
        #Ask AI
        user_input = input("Ask: ")
        
        #Quit
        if user_input.lower().strip() == "quit" or user_input.lower().strip() == "exit":
            print(f"AI: Goodbye!")
            break
        
        if count == 3:
            summarize = client.interactions.create(
                model="gemini-3.5-flash-lite",
                input="""
                summarize our chat in 5 short lines.
                """,
                previous_interaction_id=previous_id,
            )
            user_input = f"Summary of our chat: {summarize.output_text}\n\nQuestion: {user_input}"
            previous_id = None
            count = 0
            print(f"\n summary AI submitted is: {user_input}")
            
        
        
        first = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=user_input,
            tools=TOOLS,
            previous_interaction_id=previous_id,
        )
        
        
        MAX_ATTEMPTS = 5
        current = first
        previous_id = current.id
        i = 0
        tool_used = []
        while True:
            steps = [s for s in current.steps if s.type == "function_call"]

            if not steps:
                print(f"AI: {current.output_text}\n\n{tool_used}")
                break
            
            function_input = []
            
            for step in steps:
                try:
                    if step.name == "read_file":
                        result = read_file(**step.arguments)
                    elif step.name == "call_api":
                        result = call_api(**step.arguments)
                    elif step.name == "query_db": 
                        result = query_db(**step.arguments)
                    elif step.name == "calculator":
                        result = calculator(**step.arguments)
                    elif step.name == "get_time":
                        result = get_time(**step.arguments)
                    else:
                        raise ValueError(f"Unknown tool: {step.name}")
                except Exception as e:
                    result = f"Error: {e}"
                    
                function_input.append({
                    'type': 'function_result',
                    'name': step.name,
                    'call_id': step.id,
                    'result': [{ 'type': 'text', 'text': str(result)}],
                })
                tool_used.append(step.name)
            
            second = client.interactions.create(
                model="gemini-3.5-flash-lite",
                tools=TOOLS,
                previous_interaction_id=previous_id,
                input=function_input,
            )
            previous_id = second.id
            current = second
            i += 1
            if i == MAX_ATTEMPTS:
                raise RuntimeError("Too many attempts")
        
        count += 1
        
def main():
    memory()


if __name__ == "__main__":
    main()
    
