# AI Learning Assistant 🤖📚

Your personal AI-powered study companion. Ask questions, take notes, generate quizzes, and more right from your terminal! Built using Python and the Google Gemini API.

## Features

- **Interactive CLI Chat:** A beautiful terminal interface powered by `rich` to chat with your AI learning assistant.
- **Tool Calling (Function Calling):** The assistant can perform actions on your behalf by calling Python functions.
- **Built-in Tools:**
  - **Take Notes:** Save learning notes to your local disk (`/notes` directory).
  - **List Notes:** List all your saved notes.
  - **Generate Quizzes:** Have the AI generate a customized multiple-choice quiz on any topic.
  - **Summarize Text:** Instantly summarize long passages of text.
  - **Current Time:** Get the current date and time.
- **Rate Limit Handling:** Fully featured retry logic with exponential backoff to handle free-tier API rate limits (429 errors).
- **Session Info:** Keep track of your token usage and message history size.

## Prerequisites

- Python 3.10+
- A Google Gemini API Key

## Setup

1. **Install dependencies:**
   Make sure you have your requirements installed.
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables:**
   Copy `.env.example` to `.env` and add your Google Gemini API key.
   ```bash
   cp .env.example .env
   ```
   Open `.env` and set:
   ```env
   GOOGLE_API_KEY=your_api_key_here
   ```

## Usage

Start the AI Learning Assistant by running the main interface:

```bash
python main.py
```

### Slash Commands

While in the chat interface, you can type the following commands for quick actions:

| Command   | Description                          |
|-----------|--------------------------------------|
| `/help`   | Show the help message                |
| `/reset`  | Clear conversation history           |
| `/notes`  | List all your saved notes            |
| `/info`   | Show session information             |
| `quit`    | Exit the application                 |
| `exit`    | Exit the application                 |

### Example Prompts

Here are a few ways to interact with the assistant to leverage its tools:

- **Learn:** *"Explain quantum computing in simple terms"*
- **Take notes:** *"Take a note about Python data types. It should include int, float, str, list, and dict."*
- **Quiz:** *"Give me a quiz on JavaScript basics"*
- **Summarize:** *"Summarize this text: [paste long text here]"*

## Testing API Quotas

If you are using the free tier and suspect you are hitting rate limits, you can run the included testing script:

```bash
python test_quota.py
```
This will send multiple sequential requests to test how close you are to your per-minute or daily quota limits.

## Project Structure

- `main.py` - The beautiful terminal CLI interface.
- `agent.py` - The core AI learning agent combining Gemini with tool handling and rate limit backoff.
- `tools.py` - Custom Python functions exposed to Gemini as callable tools.
- `test_quota.py` - Script to verify remaining API quota limits.
- `requirements.txt` - Python package dependencies.
