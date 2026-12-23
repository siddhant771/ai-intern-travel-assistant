import json
from datetime import datetime
from pathlib import Path


LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "tool_calls.jsonl"


def log_tool_call(tool_name, arguments, result=None, error=None):

    log_entry = {
        "timestamp": datetime.now().astimezone().isoformat(),
        "tool_name": tool_name,
        "arguments": arguments,
        "result": result,
        "error": error
    }

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(log_entry, ensure_ascii=False) + "\n")