
import json

from app.llm.base import BaseLLM
from app.tools.registry import TOOL_SCHEMAS, execute_tool


class HelpdeskAgent:

    def __init__(
        self,
        llm: BaseLLM,
        max_iterations: int = 5,
    ):
        self.llm = llm
        self.max_iterations = max_iterations

    def run(self, user_message: str) -> str:

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a Helpdesk Ticket Triage Agent. "
                    "Analyze technical support requests carefully. "
                    "Use the available tools when you need information "
                    "about services or historical incidents. "
                    "Do not invent database information. "
                    "Explain your findings clearly."
                ),
            },
            {
                "role": "user",
                "content": user_message,
            },
        ]

        for iteration in range(self.max_iterations):

            response = self.llm.generate(
                messages=messages,
                tools=TOOL_SCHEMAS,
            )

            if response.type == "text":
                return response.content or ""

            if response.type == "tool_call":

                if not response.tool_calls:
                    raise RuntimeError(
                        "LLM returned tool_call without any tool calls."
                    )

                # Preserve the assistant's tool requests in conversation history.
                assistant_tool_calls = []

                for tool_call in response.tool_calls:
                    assistant_tool_calls.append(
                        {
                            "name": tool_call.name,
                            "arguments": tool_call.arguments,
                            "call_id": tool_call.call_id,
                        }
                    )

                    messages.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": assistant_tool_calls,
                        "provider_data": response.provider_data,
                    })

                # Execute each requested tool and send its result back.
                for tool_call in response.tool_calls:

                    try:
                        result = execute_tool(
                            tool_name=tool_call.name,
                            arguments=tool_call.arguments,
                        )

                        tool_result = {
                            "success": True,
                            "result": result,
                        }

                    except Exception as error:
                        tool_result = {
                            "success": False,
                            "error": str(error),
                        }

                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.call_id,
                            "name": tool_call.name,
                            "content": json.dumps(
                                tool_result,
                                default=str,
                            ),
                        }
                    )

            else:
                raise ValueError(
                    f"Unsupported LLM response type: {response.type}"
                )

        raise RuntimeError(
            f"Agent exceeded the maximum of "
            f"{self.max_iterations} iterations."
        )
