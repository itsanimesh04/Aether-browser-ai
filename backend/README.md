# Web Navigator AI Agent - Backend

AI Agent for autonomous web navigation and automation using natural language instructions.

## Features

- **Natural Language Processing**: Process user instructions via LLM (OpenAI or local)
- **Browser Automation**: Automated web browsing using Playwright
- **Image Analysis**: OCR and metadata extraction from uploaded images
- **Task Management**: SQLite-based task storage and retrieval
- **Flexible LLM Support**: Works with OpenAI API or local LLM (Ollama)
- **RESTful API**: FastAPI-based REST endpoints
- **Docker Ready**: Containerized deployment

## Quick Start

### Prerequisites
- Python 3.11+
- Docker (optional)
- Tesseract OCR (for image processing)

### Local Development Setup

1. **Clone and setup**
```bash
git clone <your-repo>
cd web-navigator-backend