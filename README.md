# InvestAI – AI-Powered Investment Analysis

InvestAI is a Python-based investment analysis project that uses AI agents to analyse an investor profile, assess risk, suggest investments, retrieve market prices, and prepare an investment summary.

The project provides a web interface built with Flask, HTML, CSS, and JavaScript. Its AI workflow uses the configured LLM provider (Groq, if configured in `config.py`) and the agent modules in the `src` directory.

> **Disclaimer:** InvestAI is an educational project, not a registered investment adviser. Its outputs may be incomplete or inaccurate and should not be treated as personalised financial advice. Verify all market data and research independently before making investment decisions.

## Features

- Accepts investor profile information through a web interface.
- Analyses the investor profile.
- Calculates or evaluates investment risk.
- Allocates capital based on the analysis workflow.
- Suggests investments.
- Fetches market prices.
- Produces a consolidated investment summary.

The exact analysis and recommendations depend on the logic implemented in the agent files and the availability of the configured LLM and market-data services.

## Project structure

The application code and frontend assets are kept inside the `src` folder:

```text
InvestAI/
│
├── README.md
├── requirements.txt
├── README.md
│
└── src/
    ├── static/
    ├── templates/
    ├── .env
    ├── app.py
    ├── capitalallocationagent.py
    ├── config.py
    ├── app-initail-flask-api.py
    ├── fetchpricesagent.py
    ├── investmentsuggestionagent.py
    ├── main.py
    ├── profileanalyseragent.py
    ├── riskcalculatoragent.py
    ├── summaryagent.py
    └── userinput.py
```

## Technology

- Python
- Flask
- HTML, CSS, and JavaScript
- LangChain / LangGraph / CrewAI (depending on the packages used by your implementation)
- Groq API (if configured as the LLM provider)
- yfinance (if used by the price-fetching agent)

## Prerequisites

Install the following before running the project:

- Python 3.10 or later (use a version supported by all packages in your `requirements.txt`).
- Git
- A Groq account and API key, if your `config.py` uses Groq.

## 1. Get a Groq API key

If the project uses Groq as its LLM provider:

1. Open the [Groq Console](https://console.groq.com/).
2. Sign up or log in.
3. Open the [API Keys page](https://console.groq.com/keys).
4. Select **Create API Key**.
5. Give the key a name, for example `InvestAI-Local`.
6. Create the key and copy it. Store it securely; do not share it.

Create a file named `.env` inside the `src` folder:

```text
src/.env
```

Add your key:

```env
GROQ_API_KEY=gsk_your_actual_key_here
```

Replace the example value with your actual key. Do not add quotation marks unless your configuration specifically requires them.

Your `config.py` should load the `.env` file from the `src` folder. For example:

```python
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing. Check src/.env")
```

Use the variable expected by your existing code if it has a different name. Never place the API key in frontend JavaScript, HTML, or a public GitHub repository.


### Create the `.env` File

**Note:**
Inside the project's `src` folder, create a new file named `.env`.

Add the following configuration:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=qwen/qwen3.8-27b
```

**Note:** Replace `your_groq_api_key_here` with your actual Groq API key.

## 2. Create and activate a virtual environment

Run these commands from the **InvestAI project root** (the folder containing `README.md` and `requirements.txt`).

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Install the requirements

With the virtual environment activated, run this from the project root:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Make sure `requirements.txt` includes every third-party package imported by your application and agent files. For example, your code may require Flask, python-dotenv, LangChain, LangGraph, CrewAI, LiteLLM, or yfinance. Keep only the packages your implementation actually uses, and ensure their versions are compatible.

To check installed packages:

```bash
python -m pip list
```

## 4. Run the application

From the project root, run:

```bash
python src/app.py
```

If your Flask app uses a different startup configuration, follow the run settings in `src/app.py`.

Once the server starts, open this address in your browser:

```text
http://127.0.0.1:5000/
```

To stop the local server, press `Ctrl + C` in the terminal.

## Troubleshooting

- **`GROQ_API_KEY is missing`:** Check that `src/.env` exists, the variable name matches your code, and `config.py` loads that exact file.
- **`ModuleNotFoundError`:** Activate the virtual environment and install the missing package. Add it to `requirements.txt` so the setup is repeatable.
- **Port 5000 is already in use:** Stop the other process using that port or configure Flask to use another available port.
- **LLM/API errors:** Check the API key, provider account limits, model name, network connection, and provider status.
- **Price-fetching errors:** Check the ticker symbol, market-data availability, and the data provider's response.

## Future improvements

Possible enhancements include automated tests, structured logging, improved error handling, historical backtesting, portfolio tracking, and deployment configuration.

---