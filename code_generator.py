# modules/code_generator.py
import json
import re
import logging
from groq import Groq, APIError, RateLimitError

logger = logging.getLogger(__name__)

QUESTION_GEN_PROMPT = """You are an expert Python Software Architect.
Analyze the user's project description and generate exactly 3 highly relevant multiple-choice questions to clarify technical requirements.
Output MUST be a valid JSON array containing exactly 3 objects.
Format: [{"question": "String", "options": ["A", "B", "C", "D"], "answer_key": "string"}, ...]
Do NOT include markdown, explanations, or extra text. Just raw JSON."""

CODE_GEN_PROMPT = """You are a Senior Python Developer. Generate COMPLETE, production-ready code based on the request and clarifications.
RULES: 100% runnable, all imports, type hints, docstrings, error handling, PEP-8.
Structure: Brief overview → Full code → requirements.txt → 🚀 How to Run."""

def generate_dynamic_questions(prompt: str, client: Groq) -> list:
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": QUESTION_GEN_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=600
            # Removed response_format to avoid strict validation conflicts
        )
        raw = response.choices[0].message.content.strip()

        # 🔍 Robust JSON Extraction
        # Strip markdown code blocks
        raw = re.sub(r'^```(?:json)?\s*', '', raw, flags=re.IGNORECASE)
        raw = re.sub(r'\s*```$', '', raw)

        # Parse JSON
        data = json.loads(raw)

        # Handle if API wraps array in object
        if isinstance(data, dict) and "questions" in data:
            data = data["questions"]
        elif not isinstance(data, list):
            logger.warning(f"API returned unexpected type: {type(data)}")
            return []

        # ✅ Validate structure
        valid_questions = []
        for q in data[:3]:  # Limit to 3
            if isinstance(q, dict) and all(k in q for k in ["question", "options", "answer_key"]):
                valid_questions.append(q)

        if len(valid_questions) == 0:
            logger.error(f"No valid questions parsed. Raw: {raw[:200]}")
            return []

        return valid_questions

    except json.JSONDecodeError as e:
        logger.error(f"JSON Parse Error: {e}. Raw: {raw[:200]}")
        return []
    except Exception as e:
        logger.error(f"Question generation failed: {e}")
        return []

def generate_final_code(prompt: str, answers: dict, client: Groq) -> str:
    try:
        context = f"ORIGINAL REQUEST: {prompt}\n\nUSER CLARIFICATIONS:\n"
        for k, v in answers.items():
            context += f"- {k}: {v}\n"

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": CODE_GEN_PROMPT},
                {"role": "user", "content": context}
            ],
            temperature=0.2,
            max_tokens=4000,
            timeout=45
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Generation failed: {str(e)}"
def handle_followup(prompt: str, chat_history: list, client: Groq) -> str:
    try:
        api_messages = [{"role": msg["role"], "content": msg["content"]} for msg in chat_history]
        api_messages.insert(0, {"role": "system", "content": """You are a Senior Python Developer. Continue refining, explaining, or modifying the existing code based on user follow-ups.
- Keep responses concise and code-focused.
- If user asks for changes, output ONLY the modified code blocks with clear filenames.
- Maintain the same architecture and style established earlier."""})
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=api_messages,
            temperature=0.3,
            max_tokens=3000,
            timeout=30
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Follow-up failed: {str(e)}"