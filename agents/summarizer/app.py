import os
import logging
import time
import requests
from openai import OpenAI, RateLimitError, APIError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

logger = logging.getLogger("summarizer")

INPUT_FILE = "/data/ingested.txt"
OUTPUT_FILE = "/data/summary.txt"

SYSTEM_PROMPT = (
    "You are a helpful assistant that summarizes long text "
    "into key bullet points. Each bullet should be one concise sentence "
    "capturing a core insight."
)

MAX_RETRIES = 3
RETRY_DELAY = 5

# Detect if OpenAI API key exists
USE_OPENAI = bool(os.getenv("OPENAI_API_KEY"))

# Initialize OpenAI client
client = OpenAI()


# -------------------------------
# OpenAI Summarization
# -------------------------------
def summarize_openai(text):

    for attempt in range(MAX_RETRIES):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": text}
                ],
                temperature=0.3,
                max_tokens=500
            )

            return response.choices[0].message.content

        except RateLimitError:
            logger.warning("OpenAI rate limit hit. Retrying...")
        except APIError as e:
            logger.error(f"OpenAI API error: {e}")

        time.sleep(RETRY_DELAY)

    raise RuntimeError("OpenAI summarization failed after retries")


# -------------------------------
# Ollama Local Summarization
# -------------------------------
def summarize_ollama(text):

    url = "http://host.docker.internal:11434/api/generate"

    payload = {
        "model": "gemma:2b",
        "prompt": f"Summarize the following text into bullet points:\n\n{text}",
        "stream": False,
        "options": {
            "temperature": 0.7,
            "num_predict": 500
        }
    }

    try:
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()

        data = response.json()
        return data.get("response", "No response from Ollama")

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Ollama request failed: {e}")


# -------------------------------
# Main Pipeline
# -------------------------------
def main():

    if not os.path.exists(INPUT_FILE):
        logger.error(f"Input file not found: {INPUT_FILE}")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        raw_text = f.read()

    if not raw_text.strip():
        logger.warning("Input text is empty")
        summary = "No content available to summarize."

    else:
        try:

            if USE_OPENAI:
                logger.info("Using OpenAI API for summarization")
                summary = summarize_openai(raw_text)

            else:
                logger.info("Using Ollama local model for summarization")
                summary = summarize_ollama(raw_text)

        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            summary = f"Summarization failed: {e}"

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(summary)

    logger.info(f"Summary written to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()