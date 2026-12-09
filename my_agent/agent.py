from google.adk.agents.llm_agent import Agent
import os, requests, sqlite3
from datetime import datetime

def calculator(a: float, b: float, op: str) -> dict:
    """Do math on two numbers. With 'op' being the operation."""
    print(f"TOOL CALLED: {a} {op} {b}")
    if op == 'add' or op == '+':
        return { "status": "success", "result": a + b}
    elif op == 'subtract' or op == '-':
        return { "status": "success", "result": a - b}
    elif op == 'multiply' or op == '*':
        return { "status": "success", "result": a * b}
    elif op == 'divide' or op == '/':
        if b == 0:
            return { "status": "error", "error_message": "cannot divide by zero."}
        return { "status": "success", "result": a / b}
    else:
        return { "status": "error", "error_message": "Unknown operator."}   

def read_file(path: str) -> dict:
    """Read a .md file from the notes folder. 'path' is the file path"""
    ALLOWED_DIR = os.path.abspath("notes")
    full_path = os.path.abspath(path)
    if not full_path.startswith(ALLOWED_DIR + os.sep):
        return { "status": "error", "result": "Files inside the 'notes' folder only are allowed."}
    if not full_path.endswith(".md"):
        return { "status": "error", "result": "Only MD files are allowed."}
    try:
        with open(full_path, 'r', encoding='utf-8') as f:
            return { "status": "success", "result": f.read()}
    except FileNotFoundError:
        return { "status": "error", "result": f"File not found."}
    
def call_api(url: str) -> dict:
    """Sends a GET request to a web address adn returns the reply text."""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return { "status": "error", "result": "Error: could not reach the address."}
        
        return { "status": "success", "result": response.text[:2000]}
    except requests.RequestException as e:
        return {"status": "error", "result": f"Error: {str(e)}"}

def query_db(sql: str) -> dict:
    """Runs a read-only SQL SELECT query on the database and returns the rows."""
    if not sql.strip().lower().startswith('select'):
        return { "status": "error", "result": "Only select queries are allowed."}
    
    try: 
        conn = sqlite3.connect("test.db")
        cursor = conn.cursor()

        cursor.execute(sql)
        rows = cursor.fetchall()
        conn.close()
        
        return { "status": "success", "result": str(rows[:20])}
    except sqlite3.Error as e:
        return { "status": "error", "result": f"Error: {e}"}
        
def get_time() -> dict:
    """Returns the current time"""
    return { "status": "success", "resutl": datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

root_agent = Agent(
    model='gemini-3.5-flash',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge',
    tools=[calculator, read_file, call_api, query_db, get_time],
)

 
    
    