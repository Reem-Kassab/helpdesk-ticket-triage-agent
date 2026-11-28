
from app.tools.incident_tools import search_incidents
from app.tools.service_tools import lookup_service
from app.schemas.tools import (
    SearchIncidentsArgs,
    LookupServiceArgs,
)

# 1. Python functions available for execution
TOOL_FUNCTIONS = {
    "search_incidents": search_incidents,
    "lookup_service": lookup_service,
}

TOOL_ARGUMENT_MODELS = {
    "search_incidents": SearchIncidentsArgs,
    "lookup_service": LookupServiceArgs,
}


# 2. Tool descriptions and parameter schemas
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_incidents",
            "description": (
                "Search historical IT incidents to find "
                "previously reported problems similar to the current issue."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "Keywords describing the problem."
                    },
                    "service_name": {
                        "type": ["string", "null"],
                        "description": "Optional affected service name."
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of incidents to return."
                    }
                },
                "required": ["keyword"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_service",
            "description": (
                "Retrieve information about an IT service, "
                "including its criticality and responsible team."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "service_name": {
                        "type": "string",
                        "description": "Exact name of the service."
                    }
                },
                "required": ["service_name"],
                "additionalProperties": False
            }
        }
    }
]


# 3. Execute a registered tool
def execute_tool(tool_name: str, arguments: dict):

    if tool_name not in TOOL_FUNCTIONS:
        raise ValueError(f"Unknown tool: {tool_name}")

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a dictionary.")

    argument_model = TOOL_ARGUMENT_MODELS[tool_name]

    validated_arguments = argument_model.model_validate(arguments)

    tool_function = TOOL_FUNCTIONS[tool_name]

    return tool_function(**validated_arguments.model_dump())
