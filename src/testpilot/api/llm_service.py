import os
import re

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

MODEL_NAME = "gemini-3.8-flash"


def generate_response(prompt):
    """
    Generate a response using the Gemini LLM.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found.")

    llm = ChatGoogleGenerativeAI(
        model=MODEL_NAME,
        google_api_key=api_key,
        max_retries=3,
        timeout=180,
    )

    response = llm.invoke(prompt)

    content = response.content

    # Handle list-based response content
    if isinstance(content, list):
        text_parts = []

        for block in content:
            if isinstance(block, dict) and "text" in block:
                text_parts.append(block["text"])
            elif isinstance(block, str):
                text_parts.append(block)

        content = "\n".join(text_parts)

    # Validate response
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError(
            "Gemini returned an empty or unsupported response."
        )

    return content.strip()


def clean_generated_code(code):
    """
    Clean LLM-generated Python code by removing
    markdown fences and numbered list prefixes.
    """

    if not isinstance(code, str):
        raise TypeError("Generated code must be a string.")

    code = code.strip()

    # Remove markdown code fences
    if code.startswith("```"):
        lines = code.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        code = "\n".join(lines)

    code = code.strip()

    # Remove numbered list prefixes such as "1. "
    code = re.sub(r"^\s*\d+\.\s+", "", code, count=1)

    return code.strip()