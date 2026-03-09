"""
Tools module for the AI Learning Agent.

Each function here is exposed to the Gemini model as a callable tool
via function-calling. Gemini reads the docstrings and type hints to
understand the parameters and purpose of each tool.
"""

import json
import os
from datetime import datetime
from pathlib import Path

# Directory where notes are stored
NOTES_DIR = Path(__file__).parent / "notes"


def take_note(title: str, content: str) -> str:
    """Save a learning note to disk.

    Args:
        title: A short title for the note (used as filename).
        content: The body text of the note.

    Returns:
        A confirmation message with the file path.
    """
    NOTES_DIR.mkdir(exist_ok=True)

    # Sanitize the title for use as a filename
    safe_title = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in title)
    safe_title = safe_title.strip().replace(" ", "_")
    filename = f"{safe_title}.md"
    filepath = NOTES_DIR / filename

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    note_content = f"# {title}\n\n_Created: {timestamp}_\n\n{content}\n"

    filepath.write_text(note_content, encoding="utf-8")
    return f"✅ Note saved: {filepath}"


def list_notes() -> str:
    """List all saved learning notes.

    Returns:
        A formatted list of note filenames, or a message if none exist.
    """
    if not NOTES_DIR.exists():
        return "📂 No notes found yet. Ask me to take a note!"

    notes = sorted(NOTES_DIR.glob("*.md"))
    if not notes:
        return "📂 No notes found yet. Ask me to take a note!"

    lines = ["📒 **Your Notes:**", ""]
    for i, note in enumerate(notes, 1):
        # Read first line (title) for display
        first_line = note.read_text(encoding="utf-8").split("\n")[0].strip("# ").strip()
        size = note.stat().st_size
        lines.append(f"{i}. **{first_line}** ({note.name}, {size} bytes)")

    return "\n".join(lines)


def generate_quiz(topic: str, num_questions: int = 3) -> str:
    """Generate a learning quiz on a given topic.

    The agent will create the quiz questions itself using its knowledge.
    This tool returns a structured prompt for the agent to follow.

    Args:
        topic: The subject to quiz the user on.
        num_questions: How many questions to generate (default 3).

    Returns:
        A formatted quiz prompt for the agent.
    """
    return (
        f"🧠 **Quiz Time: {topic}**\n\n"
        f"Please generate {num_questions} multiple-choice questions about '{topic}'.\n"
        f"For each question:\n"
        f"- Provide 4 options (A, B, C, D)\n"
        f"- Mark the correct answer\n"
        f"- Add a brief explanation for why the answer is correct\n\n"
        f"Format the quiz clearly with numbered questions."
    )


def summarize_text(text: str) -> str:
    """Summarize a long passage of text.

    The agent will process the text and return a concise summary.

    Args:
        text: The text to summarize.

    Returns:
        A prompt instructing the agent to summarize the given text.
    """
    word_count = len(text.split())
    return (
        f"📝 **Summarize the following text** ({word_count} words):\n\n"
        f"---\n{text}\n---\n\n"
        f"Provide:\n"
        f"1. A one-paragraph summary\n"
        f"2. Key takeaways as bullet points\n"
        f"3. Any important terms or concepts mentioned"
    )


def get_current_time() -> str:
    """Get the current date and time.

    Returns:
        A formatted string with the current date and time.
    """
    now = datetime.now()
    return (
        f"🕐 **Current Date & Time:**\n"
        f"- Date: {now.strftime('%A, %B %d, %Y')}\n"
        f"- Time: {now.strftime('%I:%M:%S %p')}\n"
        f"- Timezone: Local"
    )


# Registry of all tools available to the agent
ALL_TOOLS = [
    take_note,
    list_notes,
    generate_quiz,
    summarize_text,
    get_current_time,
]
