---
title: EcoPack
emoji: ♻️
colorFrom: green
colorTo: blue
sdk: docker
pinned: false
---

# EcoPack

AI-powered sustainable packaging recommendation system using FastAPI, machine learning, and Groq AI.

## Prerequisites

- Python 3.10+
- A Groq API key (optional, for the AI chatbot; falls back to built-in responses if not set)

## Quick Start

### 1. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and add your Groq API key:

```bash
cp .env.example .env
```

### 4. (Optional) Train the ML model

Pre-trained model files are already included in `models/`. To retrain from `data/sample_dataset.csv`:

```bash
python train_model.py
```

### 5. Run the application

```bash
uvicorn main:app --reload
```

Then open your browser to:
- **App:** http://127.0.0.1:8000
- **API Docs (Swagger):** http://127.0.0.1:8000/docs