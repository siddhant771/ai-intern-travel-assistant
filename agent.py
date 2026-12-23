
import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

from mock_tools import TOOL_FUNCTIONS
from tool_definitions import travel_tools


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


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
"""


class TravelAgent:

    def __init__(self):

        # Remember the user's budget throughout the conversation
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

        # Extract and remember nightly budget from user message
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

        # Maximum 5 tool execution rounds
        for round_number in range(5):

            function_calls = response.function_calls

            # No more tool calls: return Gemini's final answer
            if not function_calls:
                return response.text

            function_responses = []

            for function_call in function_calls:

                tool_name = function_call.name
                tool_args = dict(function_call.args or {})

                print(f"\n[TOOL CALL] {tool_name}")
                print(f"[ARGUMENTS] {tool_args}")

                try:

                    tool_function = TOOL_FUNCTIONS.get(tool_name)

                    if tool_function is None:
                        raise ValueError(
                            f"Unknown tool: {tool_name}"
                        )

                    # Execute the actual Python tool
                    result = tool_function(**tool_args)

                    # Enforce budget filtering in Python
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

                    function_response = {
                        "result": result
                    }

                except Exception as error:

                    print(f"[TOOL ERROR] {error}")

                    function_response = {
                        "error": str(error)
                    }

                # Send tool result back to Gemini
                function_responses.append(
                    types.Part.from_function_response(
                        name=tool_name,
                        response=function_response
                    )
                )

            # Gemini processes tool results and decides next action
            response = self.chat.send_message(function_responses)

        return (
            "I reached the maximum number of tool execution rounds. "
            "Please try a simpler request."
        )
