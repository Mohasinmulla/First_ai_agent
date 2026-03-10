# Multi-Agent AI Digest System

A simple **multi-agent pipeline** that processes text files (meeting notes, newsletters, etc.) and generates a **daily summarized digest**.

Pipeline flow:

Input → Ingestor → Prioritizer → Summarizer → Formatter → Daily Digest

---

# Project Structure

multi-agent-digest
│
├── agents
│ ├── formatter
│ ├── ingestor
│ ├── prioritizer
│ └── summarizer
│
├── data
│   / input
│     ├── meeting_notes.txt
│     └── newsletter.txt
│ 
│ 
│ 
│
├── output
│ └── daily_digest.md  # genrates after running agent 
│
├── tests
│ └── test_prioritizer.py
│
├── docker-compose.yml
├── .env
└── README.md



---

# Agents

Each agent runs in its own Docker container.

- **Ingestor** – Collects input text files  
- **Prioritizer** – Assigns priority using keywords  
- **Summarizer** – Generates bullet-point summaries  
- **Formatter** – Creates the final markdown digest  

---

# Running the Project

Build and run the system using Docker:

```bash
docker compose up --build

```

The final digest will be generated at:

   - output/daily_digest.md


## OpenAI Mode (Online)

Add your API key in the `.env` file:

```env
OPENAI_API_KEY=your_api_key

```
Then run the project:

```
docker compose up --build
```

## Ollama Mode (Offline)

If no API key is provided, the system will automatically use a local Ollama model.

Start Ollama before running Docker:

```
ollama serve
ollama pull gemma:2b
```
Then run the project:

```
docker compose up --build
```