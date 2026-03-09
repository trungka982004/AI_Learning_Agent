"""
Core AI Learning Agent module.

Wraps the Google Gemini API with multi-turn conversation support
and tool-calling capabilities.
"""

import os
import sys
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import ALL_TOOLS

# Load environment variables from .env
load_dotenv()

# System instruction that shapes the agent's personality
SYSTEM_INSTRUCTION = """You are a friendly and knowledgeable AI Learning Assistant. Your goal is to help users learn new concepts, retain knowledge, and stay motivated.

Guidelines:
- Explain concepts clearly, using analogies and examples when helpful.
- Break down complex topics into digestible pieces.
- Encourage curiosity and ask follow-up questions to deepen understanding.
- When the user asks you to take notes, generate quizzes, or summarize text, use the available tools.
- Keep responses concise but thorough.
- Use markdown formatting for readability (headers, bullet points, bold text, code blocks).
- If you don't know something, say so honestly rather than guessing.
- Celebrate the user's progress and effort!
"""


class LearningAgent:
    """An AI-powered learning assistant using Google Gemini."""

    def __init__(self):
        """Initialize the agent with the Gemini API client."""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("❌ Error: GOOGLE_API_KEY not found in environment.")
            print("   Please set it in your .env file.")
            print("   See .env.example for the template.")
            sys.exit(1)

        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-2.5-flash"
        self.history: list[types.Content] = []

    def chat(self, user_message: str) -> str:
        """Send a message to the agent and get a response.

        Handles tool calls automatically — if the model requests a tool,
        the tool is executed and the result is fed back to the model.

        Args:
            user_message: The user's input message.

        Returns:
            The agent's text response.
        """
        # Add the user message to history
        self.history.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)],
            )
        )

        # Build the request config
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=ALL_TOOLS,
            temperature=0.7,
            max_output_tokens=4096,
        )

        # Generate a response (may produce tool calls)
        response = self._generate_content_with_retry(
            model=self.model,
            contents=self.history,
            config=config,
        )

        # Process tool calls in a loop until the model produces a final text response
        while response.candidates and self._has_function_calls(response):
            # Extract and execute function calls
            function_call_parts = []
            function_response_parts = []

            for part in response.candidates[0].content.parts:
                if part.function_call:
                    function_call_parts.append(part)
                    result = self._execute_tool(part.function_call)
                    function_response_parts.append(
                        types.Part.from_function_response(
                            name=part.function_call.name,
                            response={"result": result},
                        )
                    )

            # Add model's function call to history
            self.history.append(
                types.Content(
                    role="model",
                    parts=response.candidates[0].content.parts,
                )
            )

            # Add function results to history
            self.history.append(
                types.Content(
                    role="user",
                    parts=function_response_parts,
                )
            )

            # Get the next response from the model
            response = self._generate_content_with_retry(
                model=self.model,
                contents=self.history,
                config=config,
            )

        # Extract the final text response
        if response.candidates and response.candidates[0].content.parts:
            reply = response.candidates[0].content.parts[0].text or ""
        else:
            reply = "I'm sorry, I couldn't generate a response. Please try again."

        # Add the model response to history
        self.history.append(
            types.Content(
                role="model",
                parts=[types.Part.from_text(text=reply)],
            )
        )

        return reply

    def reset(self):
        """Clear conversation history to start fresh."""
        self.history.clear()

    def get_history_length(self) -> int:
        """Return the number of messages in the conversation history."""
        return len(self.history)

    def _has_function_calls(self, response) -> bool:
        """Check if the response contains any function calls."""
        if not response.candidates:
            return False
        for part in response.candidates[0].content.parts:
            if part.function_call:
                return True
        return False

    def _execute_tool(self, function_call) -> str:
        """Execute a tool function call and return the result.

        Args:
            function_call: The function call object from the model.

        Returns:
            The string result of the tool execution.
        """
        # Build a map of tool names to functions
        tool_map = {func.__name__: func for func in ALL_TOOLS}

        func_name = function_call.name
        func_args = dict(function_call.args) if function_call.args else {}

        if func_name not in tool_map:
            return f"❌ Unknown tool: {func_name}"

        try:
            result = tool_map[func_name](**func_args)
            return str(result)
        except Exception as e:
            return f"❌ Tool error ({func_name}): {e}"

    def _generate_content_with_retry(self, **kwargs):
        """Call generate_content with backoff for 429 status errors."""
        max_retries = 3
        base_delay = 33  # Wait at least 33 seconds based on the 'retry in 32s' message

        for attempt in range(max_retries):
            try:
                return self.client.models.generate_content(**kwargs)
            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                    if attempt < max_retries - 1:
                        wait_time = base_delay * (2 ** attempt)
                        print(f"\\n⚠️ Hit rate limit (429). Retrying in {wait_time} seconds (Attempt {attempt + 1}/{max_retries})...")
                        time.sleep(wait_time)
                    else:
                        print("\\n❌ Max retries reached for rate limit.")
                        raise
                else:
                    raise

