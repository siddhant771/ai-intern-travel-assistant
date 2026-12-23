
from google.genai import types


# Tool 1: Search available hotels
search_availability = types.FunctionDeclaration(
    name="search_availability",
    description="Search available hotels for a destination and date range.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "destination": {
                "type": "string",
                "description": "Destination city, such as Goa or Jaipur."
            },
            "check_in": {
                "type": "string",
                "description": "Check-in date in YYYY-MM-DD format."
            },
            "check_out": {
                "type": "string",
                "description": "Check-out date in YYYY-MM-DD format."
            },
            "adults": {
                "type": "integer",
                "description": "Number of adults."
            }
        },
        "required": ["destination", "check_in", "check_out", "adults"]
    }
)


# Tool 2: Calculate booking quote
calculate_quote = types.FunctionDeclaration(
    name="calculate_quote",
    description="Calculate the complete booking price for a selected hotel and rate.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "hotel_id": {"type": "string"},
            "rate_id": {"type": "string"},
            "check_in": {"type": "string"},
            "check_out": {"type": "string"},
            "adults": {"type": "integer"}
        },
        "required": [
            "hotel_id", "rate_id", "check_in", "check_out", "adults"
        ]
    }
)


# Tool 3: Get cancellation policy
get_cancellation_policy = types.FunctionDeclaration(
    name="get_cancellation_policy",
    description="Get the cancellation policy for a selected hotel rate.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "hotel_id": {"type": "string"},
            "rate_id": {"type": "string"},
            "check_in": {"type": "string"}
        },
        "required": ["hotel_id", "rate_id", "check_in"]
    }
)


# Group all declarations into one Gemini tool
travel_tools = types.Tool(
    function_declarations=[
        search_availability,
        calculate_quote,
        get_cancellation_policy
    ]
)
