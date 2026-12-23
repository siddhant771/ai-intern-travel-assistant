# AI Travel Assistant

A command-line travel assistant built using Python and Google Gemini Function Calling. It helps users search hotel availability, calculate booking quotes, and retrieve cancellation policies.

## Features

- Search hotels by destination, dates, and number of adults.
- Filter hotels using a nightly budget.
- Calculate booking prices, including taxes and fees.
- Retrieve cancellation policies.
- Handle missing information through follow-up questions.
- Validate invalid date ranges.
- Retry failed tool calls with bounded retries.
- Log tool calls, arguments, results, and errors.
- Maintain conversation context during a CLI session.

## Technology Stack

- Python 3
- Google Gemini 2.5 Flash
- Google Gen AI SDK
- Function Calling
- python-dotenv
- JSON

## Project Structure

```text
ai-intern-travel-assistant/
│
├── agent.py
├── main.py
├── mock_tools.py
├── tool_definitions.py
├── tool_logger.py
├── test_llm.py
├── hotels.json
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── conversations/
│   ├── scenario_1_complete_goa.txt
│   ├── scenario_2_missing_dates.txt
│   ├── scenario_3_invalid_dates.txt
│   ├── scenario_4_no_budget_match.txt
│   └── scenario_5_quote_timeout.txt
│
└── logs/
    └── tool_calls.jsonl
```

## Architecture

1. User enters a request through the CLI.
2. Gemini understands the request and selects an appropriate tool.
3. The Python agent executes the selected function.
4. The tool result is sent back to Gemini.
5. Gemini generates a response for the user.

## Available Tools

| Tool | Purpose |
|---|---|
| `search_availability` | Search available hotels |
| `calculate_quote` | Calculate booking prices |
| `get_cancellation_policy` | Retrieve cancellation policies |

The tool definitions are in `tool_definitions.py`, and implementations are provided by `mock_tools.py`.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/siddhant771/ai-intern-travel-assistant.git
cd ai-intern-travel-assistant
```

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

### 5. Run the application

```powershell
python main.py
```

Type `exit` to end the conversation.

## Error Handling and Logging

- Invalid date ranges are rejected.
- Missing information triggers follow-up questions.
- Tool execution has a maximum of two attempts.
- Provider timeouts are reported without inventing results.
- Tool execution details are recorded in `logs/tool_calls.jsonl`.

## Testing

The following assignment scenarios were tested:

1. Complete Goa hotel search with quote and cancellation policy.
2. Missing dates followed by user-provided dates.
3. Checkout date earlier than check-in date.
4. No hotels within a ₹3,000 nightly budget.
5. Quote calculation timeout with retries.

Test transcripts are available in the `conversations/` directory.

## AI Usage and References

**Runtime AI:** Google Gemini 2.5 Flash is used for understanding user requests, selecting functions, and generating responses.

**AI-assisted development:** ChatGPT was used for Python learning, implementation guidance, debugging, and documentation assistance. Code was executed and tested locally.

**Development tools:** Visual Studio Code, Python, PowerShell, Git, and GitHub.

**References:**
- [Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Google Gen AI Python SDK](https://github.com/googleapis/python-genai)
- [Python Documentation](https://docs.python.org/3/)
- [python-dotenv](https://pypi.org/project/python-dotenv/)

## Limitations

This assignment uses the fictional hotel data and mock provider supplied with the assignment. It does not make real hotel reservations or process payments.

---

**GitHub Repository:** https://github.com/siddhant771/ai-intern-travel-assistant