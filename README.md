# DEVANTRA AI – Web Prototype V1.0

A small local web chat prototype using FastAPI and Ollama. The browser talks to your own backend; the backend sends prompts to the local Ollama service.

## Requirements

- Windows 11
- Python 3.10+
- Ollama installed and running

## 1. Install the AI model

Open PowerShell:

```powershell
ollama pull qwen2.5:3b
```

The first download needs an internet connection. The model then runs locally.

## 2. Open this project folder

In PowerShell, move into the folder where you extracted the ZIP:

```powershell
cd path\to\DEVANTRA_AI_Web_V1
```

## 3. Create a virtual environment and install packages

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in the same terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 4. Start the website

Make sure Ollama is running, then run:

```powershell
py -m uvicorn app:app --reload
```

Open this address in your browser:

http://127.0.0.1:8000

## 5. Test

Try: "Explain the difference between a microprocessor and a microcontroller."

Health check:
http://127.0.0.1:8000/api/health

## Important

- This is a local prototype, not yet connected to your live Manus website.
- Do not expose the local Ollama port or this development server directly to the public internet.
- There is no login, database, subscription billing, permanent chat history, PDF upload, or live website deployment yet.
- The AI model can make mistakes. Verify academic and technical answers.
- To change the model, update `MODEL` in `app.py` and install that model with Ollama.
