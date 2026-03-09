"""
AI Learning Agent — Interactive CLI

A beautiful terminal interface for chatting with your AI learning assistant.
Powered by Google Gemini.
"""

import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text
from rich.theme import Theme

from agent import LearningAgent
from tools import list_notes

# Custom theme for a polished look
custom_theme = Theme(
    {
        "info": "cyan",
        "success": "green",
        "warning": "yellow",
        "error": "bold red",
        "user_prompt": "bold bright_green",
        "agent_label": "bold bright_magenta",
        "header": "bold bright_cyan",
        "dim": "dim white",
    }
)

console = Console(theme=custom_theme)


WELCOME_BANNER = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║              🤖  AI Learning Assistant  📚                   ║
║                                                              ║
║   Your personal AI-powered study companion.                  ║
║   Ask questions, take notes, generate quizzes, and more!     ║
║                                                              ║
║   Commands:                                                  ║
║     /help   — Show available commands                        ║
║     /reset  — Clear conversation history                     ║
║     /notes  — List your saved notes                          ║
║     /info   — Show session info                              ║
║     quit    — Exit the application                           ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
## 📖 Available Commands

| Command   | Description                          |
|-----------|--------------------------------------|
| `/help`   | Show this help message               |
| `/reset`  | Clear conversation history           |
| `/notes`  | List all your saved notes            |
| `/info`   | Show session information             |
| `quit`    | Exit the application                 |
| `exit`    | Exit the application                 |

## 💡 Things You Can Ask

- **Learn**: *"Explain quantum computing in simple terms"*
- **Notes**: *"Take a note about Python data types"*
- **Quiz**: *"Give me a quiz on JavaScript basics"*
- **Summarize**: *"Summarize this text: [paste text here]"*
- **Explore**: *"What are the best resources to learn React?"*
"""


def show_welcome():
    """Display the welcome banner."""
    console.print(WELCOME_BANNER, style="header")


def show_help():
    """Display the help text."""
    console.print(Markdown(HELP_TEXT))


def show_info(agent: LearningAgent):
    """Display session information."""
    msg_count = agent.get_history_length()
    console.print(
        Panel(
            f"📊 **Session Info**\n\n"
            f"• Messages in history: {msg_count}\n"
            f"• Model: {agent.model}\n",
            title="ℹ️  Info",
            border_style="cyan",
        )
    )


def handle_command(command: str, agent: LearningAgent) -> bool:
    """Handle special slash commands.

    Args:
        command: The command string (e.g., '/help').
        agent: The LearningAgent instance.

    Returns:
        True if a command was handled, False otherwise.
    """
    cmd = command.strip().lower()

    if cmd == "/help":
        show_help()
        return True
    elif cmd == "/reset":
        agent.reset()
        console.print("🔄 Conversation history cleared!", style="success")
        return True
    elif cmd == "/notes":
        result = list_notes()
        console.print(Markdown(result))
        return True
    elif cmd == "/info":
        show_info(agent)
        return True

    return False


def main():
    """Main entry point for the interactive CLI."""
    show_welcome()

    # Initialize the agent
    console.print("⏳ Initializing agent...", style="dim")
    try:
        agent = LearningAgent()
    except Exception as e:
        console.print(f"❌ Failed to initialize agent: {e}", style="error")
        sys.exit(1)
    console.print("✅ Agent ready! Start chatting below.\n", style="success")

    # Main conversation loop
    while True:
        try:
            # Get user input
            console.print("─" * 60, style="dim")
            user_input = console.input("[user_prompt]You ▶ [/user_prompt] ").strip()

            # Skip empty input
            if not user_input:
                continue

            # Check for exit commands
            if user_input.lower() in ("quit", "exit"):
                console.print("\n👋 Goodbye! Happy learning!", style="success")
                break

            # Check for slash commands
            if user_input.startswith("/"):
                if handle_command(user_input, agent):
                    continue
                else:
                    console.print(
                        f"❓ Unknown command: {user_input}. Type /help for options.",
                        style="warning",
                    )
                    continue

            # Send to agent and display response
            console.print("\n🤔 Thinking...\n", style="dim")

            try:
                response = agent.chat(user_input)
                console.print(
                    Panel(
                        Markdown(response),
                        title="🤖 Assistant",
                        title_align="left",
                        border_style="bright_magenta",
                        padding=(1, 2),
                    )
                )
            except Exception as e:
                console.print(f"\n❌ Error: {e}", style="error")
                console.print(
                    "Please try again. If the issue persists, check your API key.",
                    style="dim",
                )

        except KeyboardInterrupt:
            console.print("\n\n👋 Goodbye! Happy learning!", style="success")
            break


if __name__ == "__main__":
    main()
