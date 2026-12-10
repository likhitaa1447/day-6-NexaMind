# Python Chatbot Demos

Small command-line chatbot examples using the Gemini API and Hugging Face Inference API.

## Setup

Use Python 3.11 or later. From the project directory, create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file in the project directory and add the credentials for the services you plan to use:

```dotenv
GEMINI_API_KEY=your-gemini-api-key
HUGGINGFACE_API_TOKEN=your-huggingface-token
```

Keep `.env` private; it is excluded from Git.

## Run

Run one of the examples from the project directory:

| Command | Description | Credential |
| --- | --- | --- |
| `python main.py` | Interactive chat with Gemini 2.5 Flash | `GEMINI_API_KEY` |
| `python gemini_sdk.py` | Interactive chat using Gemini Interactions | `GEMINI_API_KEY` |
| `python gemini_rest.py` | Send one prompt through the Gemini REST API | `GEMINI_API_KEY` |
| `python huggingface_demo.py` | Send one prompt through Hugging Face Inference | `HUGGINGFACE_API_TOKEN` |

Type `exit` or `quit` to end the interactive chats.
