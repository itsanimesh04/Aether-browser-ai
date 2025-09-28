# 🤖 Aether-AI: Localized Web Automation Assistant

## ⚡️ Project Slogan

**Aether-AI** is a smart, privacy-focused web automation and research assistant powered by local Large Language Models (LLMs) via **Ollama**, featuring an **Intelligent Fallback** system for reliable task execution even when the primary LLM is constrained.

## ✨ Key Features

* **Local LLM Integration (Ollama):** Runs open-source LLMs (like TinyLlama) locally for task parsing, ensuring data privacy and low-latency responses.
* **Intelligent Fallback:** Automatically switches from complex LLM processing to a highly optimized, fast, rule-based text processing engine when the LLM is unavailable or returns an invalid response.
* **Simplified Prompt Engineering:** Uses a minimal, structured JSON prompt specifically optimized for resource-constrained, smaller models (e.g., TinyLlama) to maximize speed and reliability.
* **Asynchronous Task Processing (FastAPI):** Built on the FastAPI framework for high-performance, asynchronous handling of long-running web automation tasks.
* **Web Automation Core:** Translates user intent (`search`, `Maps`, `extract`, `click`, `form`) into a structured execution plan.

## 🛠 Technology Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Backend** | Python 3.10+ | Core application logic and API |
| **Web Framework** | FastAPI | High-performance API serving |
| **LLM Runtime** | Ollama | Local LLM engine and API provider |
| **Primary LLM** | TinyLlama / Gemma:2b | Fast, resource-efficient model for parsing |
| **Networking** | `aiohttp`, `requests` | Asynchronous and synchronous HTTP calls |
| **Environment** | Docker (Recommended) | Containerization for easy deployment |

## 🚀 Getting Started

### Prerequisites

1.  **Python 3.10+**
2.  **Ollama:** Must be installed and running on your machine.
    * Find installation instructions on the [Ollama website](https://ollama.com/).
3.  **Local LLM:** Pull a small, fast model like TinyLlama or Gemma. This is the model name you will use in your configuration.
    ```bash
    ollama pull tinyllama
    # OR
    # ollama pull gemma:2b
    ```

### 1. Setup Environment

```bash
# Clone the repository
git clone [YOUR_REPO_URL]
cd Aether-AI/backend

# Create a virtual environment and activate it
python -m venv venv
source venv/bin/activate  # Linux/macOS
# .\venv\Scripts\activate # Windows

# Install dependencies (assuming you have a requirements.txt)
pip install -r requirements.txt
