# Research Agent (Project 7)

An agent that searches Wikipedia, saves short notes, and answers questions.
Built with Google ADK and Gemini (`gemini-2.5-flash`).

## Tools
- `search_wikipedia`: searches Wikipedia and returns the top 3 results with short snippets.
- `save_note`: saves a titled note to `notes_output.md`.
- `calculator`: does basic math.
- `read_file`, `call_api`, `query_db`, `get_time`: tools from earlier weeks.

## Safety
- Step limit: the agent is stopped after 8 tool calls in one session.
- Logs: every tool call is saved to `agent_log.txt` with the time, tool name, and inputs.

## Run it
1. Put `GEMINI_API_KEY=your_key` in `my_agent/.env`.
2. From the root folder, run: `adk run my_agent`

## Example
Question: "Search Wikipedia for 6 different Philippine cities and save a note for each one."

What the agent did:
1. Calls 1 to 6: `search_wikipedia` for each city.
2. Calls 7 and 8: `save_note` for Manila and Cebu City.
3. Calls 9 to 12: blocked by the step limit.

The agent told me it hit the step limit, which is the right behavior.

## What I learned
- A tool is a normal Python function. Type hints and a docstring tell the model when to use it.
- A tool should return a dict, so errors go back to the model instead of crashing.
- An agent can loop. A step limit stops it, and a log shows what it did.