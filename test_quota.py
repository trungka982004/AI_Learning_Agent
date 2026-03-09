import os
import sys
import traceback
from dotenv import load_dotenv
from agent import LearningAgent
from google.genai import errors

def test_quota():
    print("Initializing Agent to test quota...")
    try:
        agent = LearningAgent()
    except Exception as e:
        print(f"Failed to initialize agent: {e}")
        return

    print(f"Agent initialized with model: {agent.model}")
    print("Testing remaining daily/minute quota by sending sequential requests.")
    print("Warning: This WILL consume your remaining request quota!")
    print("-" * 50)

    success_count = 0
    max_test_attempts = 25 # Test up to 25 to see if we hit the 20/day limit

    for i in range(1, max_test_attempts + 1):
        try:
            print(f"Test Request #{i}...", end=" ", flush=True)
            # Reset history so we don't build up token usage too fast
            agent.reset()
            response = agent.client.models.generate_content(
                model=agent.model,
                contents="Briefly tell me a random fact.",
            )
            print("✅ Success!")
            success_count += 1
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                print("\n❌ RATE LIMIT (429) REACHED!")
                print("Details:", error_msg.split("} }")[0] + "}... ") # Truncating the very long error message for readability
                break
            else:
                print(f"\n❌ UNEXPECTED ERROR: {e}")
                break

    print("-" * 50)
    print(f"Test Complete: You had at least {success_count} requests remaining in your quota before hitting a limit.")
    if success_count == max_test_attempts:
        print("You did not hit the rate limit during this test!")

if __name__ == "__main__":
    test_quota()
