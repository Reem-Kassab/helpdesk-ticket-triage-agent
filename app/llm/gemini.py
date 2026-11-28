
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.llm.base import BaseLLM, LLMResponse, ToolCall


class GeminiLLM(BaseLLM):

    def __init__(self):
        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite",
        )

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY was not found in the environment."
            )

        self.client = genai.Client(api_key=api_key)

    def _convert_tools(
        self,
        tools: list[dict],
    ) -> list[types.Tool]:

        function_declarations = []

        for tool in tools:
            function_definition = tool["function"]

            function_declaration = types.FunctionDeclaration(
                name=function_definition["name"],
                description=function_definition["description"],
                parameters_json_schema=function_definition["parameters"],
            )

            function_declarations.append(function_declaration)

        return [
            types.Tool(
                function_declarations=function_declarations
            )
        ]

    def generate(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
    ) -> LLMResponse:

        system_messages = []
        contents = []

        for message in messages:

            role = message["role"]

            if role == "system":
                system_messages.append(message["content"])

            elif role == "user":
                contents.append(
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_text(
                                text=message["content"]
                            )
                        ],
                    )
                )

            elif role == "assistant":

                if message.get("provider_data") is not None:
                    contents.append(message["provider_data"])

                elif message.get("tool_calls"):
                    parts = []

                    for tool_call in message["tool_calls"]:
                        parts.append(
                            types.Part.from_function_call(
                                name=tool_call["name"],
                                args=tool_call["arguments"],
                            )
                        )

                    contents.append(
                        types.Content(
                            role="model",
                            parts=parts,
                        )
                    )

                elif message.get("content"):
                    contents.append(
                        types.Content(
                            role="model",
                            parts=[
                                types.Part.from_text(text=message["content"])
                            ],
                        )
                    )

            elif role == "tool":
                tool_result = json.loads(message["content"])

                function_response_part = types.Part.from_function_response(
                    name=message["name"],
                    response=tool_result,
                )

                contents.append(
                    types.Content(
                        role="user",
                        parts=[function_response_part],
                    )
                )

            else:
                raise ValueError(
                    f"Unsupported message role: {role}"
                )

        config = types.GenerateContentConfig(
            system_instruction="\n".join(system_messages) or None,
            temperature=0.2,
            tools=self._convert_tools(tools) if tools else None,
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            ),
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
            config=config,
        )

        function_calls = response.function_calls

        if response.function_calls:
            tool_calls = []

            for index, function_call in enumerate(response.function_calls):
                tool_calls.append(
                    ToolCall(
                        name=function_call.name,
                        arguments=dict(function_call.args),
                        call_id=function_call.id or f"call_{index}",
                    )
                )

            return LLMResponse(
                type="tool_call",
                tool_calls=tool_calls,
                provider_data=response.candidates[0].content,
            )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return LLMResponse(
            type="text",
            content=response.text,
        )
