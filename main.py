import os
import sys

from dotenv import load_dotenv
from google import genai


SEPARATOR = "=" * 70


def print_separator() -> None:
    print(SEPARATOR)


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("GEMINI_API_KEY is missing.")
        print("Add it to a .env file before running this chatbot.")
        return

    client = genai.Client(api_key=api_key)
    chat = client.chats.create(model="gemini-2.5-flash")

    print("VS CODE TERMINAL")
    print_separator()
    print("PYTHON AI CHATBOT")
    print_separator()

    try:
        name = input("Enter your name: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return

    name = name or "User"
    print()
    print(f"Welcome {name}!")
    print("Ask me anything. Type 'exit' to quit.")

    while True:
        print()
        try:
            prompt = input(f"{name}: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not prompt:
            continue
        if prompt.lower() in {"exit", "quit"}:
            break

        try:
            response = chat.send_message(prompt)
            answer = response.text.strip() if response.text else "I could not generate a response."
        except Exception as exc:
            print()
            print(f"AI: Error: {exc}")
            continue

        print()
        print("AI:")
        print(answer)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"AI: Error: {exc}", file=sys.stderr)
