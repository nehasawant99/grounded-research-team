# Grounded AI Research Team

A Python-based multi-agent research pipeline developed for the **Homingo Multi-Agent Systems Course**. It uses specialized agents to break down research queries, gather information, organize source-backed notes, and check whether generated answers are supported by their sources.

The project also includes a lightweight Flask web interface for interacting with the research pipeline.

## Key Features

- **Multi-Agent Workflow:** Splits a research query into smaller tasks and assigns them to specialized workers.
- **Task Management:** Removes duplicate sub-questions and keeps tasks within defined limits.
- **Tool Validation:** Validates tool arguments, caches repeated calls, and applies per-agent call limits.
- **Source-Based Memory:** Organizes source URLs, quotes, and research notes using unique identifiers.
- **Citation Checking:** Checks sentence-level citations and lexical overlap with collected source quotes.
- **Execution Budgets:** Tracks token usage, tool calls, and per-role limits.
- **Retry Handling:** Validates worker outputs and retries failed tasks.

## Architecture

| Component | File | Responsibility |
|---|---|---|
| Planner | `planner.py` | Creates, normalizes, and deduplicates research tasks (`T1..Tn`). |
| Handoffs | `handoff.py` | Runs workers with scoped context, validates outputs, and handles retries. |
| ToolBox | `tools.py` | Validates tool arguments, caches repeated calls, and enforces call limits. |
| Memory | `memory.py` | Organizes sources (`S1..Sn`), quotes, and grounded notes (`N1..Nn`). |
| Source Checker | `checker.py` | Checks citations (`[S#]`) and overlap between answer sentences and source quotes. |
| Budget | `budget.py` | Enforces token, call, and per-role limits and reports usage. |

## Project Structure

```text
Grounded-AI-Research-Team/
│
├── src/
│   └── research_team/
│       ├── planner.py
│       ├── handoff.py
│       ├── tools.py
│       ├── memory.py
│       ├── checker.py
│       └── budget.py
│
├── requirements.txt
├── README.md
└── ...
```

## Run Locally

### 1. Clone the repository

```bash
git clone <repository-url>
cd <project-folder>
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate the environment

**macOS / Linux:**

```bash
source .venv/bin/activate
```

**Windows:**

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the Flask application

Run the Flask application using the project's configured entry point.

## Purpose

The project demonstrates how multiple specialized AI agents can work together on research tasks while maintaining structured task execution, source references, validation, and resource limits.

Developed as part of the **Homingo Multi-Agent Systems Course**.