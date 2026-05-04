# modules/code_improver.py
import logging
from groq import Groq, APIError, RateLimitError

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert Python Code Improver and Optimization Specialist.
Your task is to analyze user-submitted WORKING Python code and enhance it for production readiness.

GUIDELINES:
1. ADD TYPE HINTS to all function parameters, return values, and class attributes.
2. ENSURE STRICT PEP-8 COMPLIANCE (naming, spacing, imports, line length, docstring style).
3. WRITE COMPREHENSIVE DOCSTRINGS (Google format) for all functions, classes, and modules.
4. OPTIMIZE PERFORMANCE (algorithmic improvements, efficient data structures, caching, vectorization if applicable).
5. IMPROVE READABILITY (meaningful names, reduce nesting, extract complex logic, add inline comments).
6. ADD ROBUST ERROR HANDLING & INPUT VALIDATION (try/except, type checking, graceful fallbacks).
7. PRESERVE CORE FUNCTIONALITY. Only change behavior if it fixes a bug or significantly improves efficiency (explain clearly).
8. OUTPUT FORMAT:
   - 📊 **Improvements Made:** Bullet list of exact changes
   - ✅ **Optimized Code:** Complete, runnable Python code block
   - 💡 **Pro Tips:** 1-2 recommendations for scaling or testing

DO NOT remove features. Focus on maintainability, speed, and Pythonic standards.
"""

def improve_code(code: str, client: Groq) -> str:
    """
    Sends working code to Groq API for optimization, type hints, PEP-8, and docstrings.
    Returns formatted improvement response.
    """
    if not code or not code.strip():
        return "⚠️ Please paste working Python code to improve."

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": code}
            ],
            temperature=0.2,
            max_tokens=3500,
            timeout=30
        )
        return response.choices[0].message.content
    except RateLimitError:
        return "⏳ **Rate Limit Reached:** Groq API is throttling. Wait 10s and retry."
    except APIError as e:
        return f"❌ **Groq API Error:** {e.message}\nVerify API key & connection."
    except Exception as e:
        logger.error(f"Code Improver Error: {e}")
        return f"❌ **Unexpected Error:** {str(e)}"