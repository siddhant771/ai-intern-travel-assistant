
import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

from mock_tools import TOOL_FUNCTIONS
from tool_definitions import travel_tools
from tool_logger import log_tool_call


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from the .env file")


client = genai.Client(api_key=api_key)

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

MAX_TOOL_ROUNDS = 5
MAX_TOOL_ATTEMPTS = 2


SYSTEM_INSTRUCTION = """
You are a helpful travel booking assistant.

Rules:
1. Ask follow-up questions when required information is missing.
2. Never invent hotel availability, prices, or cancellation policies.
3. Use the provided tools to retrieve hotel information.
4. Apply the user's nightly budget to the room price before taxes and fees.
5. Only recommend hotels that satisfy the user's budget.
6. Explain the total price clearly when a quote is available.
7. Never claim that a booking has been made.
8. If no hotels match the budget, clearly say that no options are available.
9. If the user requests a quote but has not selected a hotel,
   search for available hotels first when sufficient details are available.
10. If required information is missing, ask follow-up questions.
11. If a tool fails, never invent its result.
12. If a tool times out after retries, explain that the result
    could not be retrieved.
13. Never assume, guess, or invent check-in or check-out dates.
14. If either date is missing, ask the user for it before calling
    search_availability.
15. Never call search_availability unless both dates are explicitly
    provided in the conversation.
16. When the user provides missing dates in a follow-up, retain the
    previously provided destination and number of adults.
17. Validate that check-out is after check-in before searching.
"""

class TravelAgent:

    def __init__(self):

        self.max_nightly_budget = None

        self.chat = client.chats.create(
            model=MODEL,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=[travel_tools],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            )
        )

    def send_message(self, message):

        budget_match = re.search(
            r"(?:budget(?:\s+is|\s+of)?|under|below|up to|max(?:imum)?)"
            r"\s*(?:₹|rs\.?\s*)?([\d,]+)",
            message,
            re.IGNORECASE
        )

        if budget_match:
            self.max_nightly_budget = int(
                budget_match.group(1).replace(",", "")
            )

        response = self.chat.send_message(message)

        for round_number in range(MAX_TOOL_ROUNDS):

            function_calls = response.function_calls

            if not function_calls:
                return response.text

            function_responses = []

            for function_call in function_calls:

                tool_name = function_call.name
                tool_args = dict(function_call.args or {})

                print(f"\n[TOOL CALL] {tool_name}")
                print(f"[ARGUMENTS] {tool_args}")

                function_response = {}

                tool_function = TOOL_FUNCTIONS.get(tool_name)

                if tool_function is None:

                    error_message = f"Unknown tool: {tool_name}"

                    log_tool_call(
                        tool_name=tool_name,
                        arguments=tool_args,
                        error={
                            "message": error_message
                        }
                    )

                    function_response = {
                        "error": error_message
                    }

                else:

                    for attempt in range(1, MAX_TOOL_ATTEMPTS + 1):

                        try:

                            print(
                                f"[ATTEMPT] "
                                f"{attempt}/{MAX_TOOL_ATTEMPTS}"
                            )

                            result = tool_function(**tool_args)

                            if (
                                tool_name == "search_availability"
                                and self.max_nightly_budget is not None
                            ):

                                hotels = result["results"]

                                filtered_hotels = [
                                    hotel for hotel in hotels
                                    if hotel["nightly_rate_inr"]
                                    <= self.max_nightly_budget
                                ]

                                result["results"] = filtered_hotels

                                result["budget_filter_inr"] = (
                                    self.max_nightly_budget
                                )

                            print(f"[RESULT] {result}")

                            log_tool_call(
                                tool_name=tool_name,
                                arguments=tool_args,
                                result=result
                            )

                            function_response = {
                                "result": result
                            }

                            break

                        except Exception as error:

                            error_message = str(error)

                            print(
                                f"[TOOL ERROR] Attempt {attempt}: "
                                f"{error_message}"
                            )

                            is_timeout = (
                                "UPSTREAM_TIMEOUT" in error_message
                                or "timed out" in error_message.lower()
                                or "timeout" in error_message.lower()
                            )

                            if (
                                is_timeout
                                and attempt < MAX_TOOL_ATTEMPTS
                            ):

                                print("[RETRY] Retrying tool call...")
                                continue

                            log_tool_call(
                                tool_name=tool_name,
                                arguments=tool_args,
                                error={
                                    "message": error_message,
                                    "attempts": attempt
                                }
                            )

                            function_response = {
                                "error": error_message,
                                "attempts": attempt
                            }

                            break

                function_responses.append(
                    types.Part.from_function_response(
                        name=tool_name,
                        response=function_response
                    )
                )

            response = self.chat.send_message(function_responses)

        return (
            "I reached the maximum number of tool execution rounds. "
            "Please try a simpler request."
        )
