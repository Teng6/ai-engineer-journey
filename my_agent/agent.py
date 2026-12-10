from google.adk.agents.llm_agent import Agent
import os, requests, sqlite3
from datetime import datetime
import logging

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

def search_wikipedia(query) -> dict :
    """Search Wikipedia and return the top 3 results with short snippets."""
    
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
        "srlimit": 3,
    }
    headers = {"User-agent": "research-agent/01"}
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        data = response.json()
        results = data['query']['search']
        return { "status": "success", "result": str(results)}
    except Exception as e:
        return { "status": "error", "result": str(e)}

def save_note(title, text) -> dict:
    """save a short note with a title to the notes file."""
    with open("notes_output.md", 'a', encoding='utf-8') as f:
        f.write(f"## {title} \n {text} \n\n")
    return { "status": "success", "result": "saved"}


logging.basicConfig(filename='agent_log.txt', level=logging.INFO,
                    format='%(asctime)s %(message)s')
MAX_TOOL_CALLS=8

def before_tool(tool, args, tool_context):
    count = tool_context.state.get('count', 0) + 1
    tool_context.state['count'] = count
    line = f'{datetime.now():%H:%M:%S} call {count}: {tool.name} {args}'
    print(line)
    with open('agent_log.txt', 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    if count > MAX_TOOL_CALLS:
        return {'status': 'error',
                'message': 'Step limit reached. Stop and answer with what you have.'}
    return None




root_agent = Agent(
    model='gemini-3.5-flash-lite',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction=(
        'You are a research assistant. '
        'For any factual question, search Wikipedia first. '
        'Do not answer from memory. '
        'After you find a key fact, save a short note with save_note. '
        'Then answer in 3 to 5 short sentences and name the Wikipedia page you used. '
        'If Wikipedia has nothing useful, say so.'
    ),
    tools=[calculator, read_file, call_api, query_db, get_time, search_wikipedia, save_note],
    before_tool_callback=before_tool,
)
