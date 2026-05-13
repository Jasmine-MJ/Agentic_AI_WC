import asyncio
import os
from database import create_database
from agent import get_reply

def show_welcome():
    print("")
    print("=" * 50)
    print("  WC Report Generation Assistant")
    print("=" * 50)
    print("  Examples:")
    print("  > Generate WC report for GPE for April 2024")
    print("  > Run report for GCP Aviation for March 2024")
    print("  > Generate WC report for ME for January 2024")
    print("  Type exit to quit")
    print("=" * 50)
    print("")

async def start_chat():
    if not os.path.exists("wc.db"):
        print("First run - loading Excel into database...")
        create_database()
    else:
        print("Database ready.")
    show_welcome()
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break
        print("Agent: thinking...\n")
        try:
            reply = await get_reply(user_input)
            print(f"Agent: {reply}\n")
        except Exception as error:
            print(f"Agent: Something went wrong - {error}\n")

if __name__ == "__main__":
    asyncio.run(start_chat())
 