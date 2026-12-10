import os

from dotenv import load_dotenv
from huggingface_hub import InferenceClient


def generate_text(prompt: str) -> str:
    load_dotenv()
    token = os.getenv("HUGGINGFACE_API_TOKEN")
    if not token:
        raise RuntimeError("HUGGINGFACE_API_TOKEN is not set")

    client = InferenceClient(token=token)
    response = client.chat.completions.create(
        model="HuggingFaceH4/zephyr-7b-beta",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    print(generate_text(input("Enter a prompt: ")))

