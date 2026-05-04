# modules/error_fixer.py
import logging
from groq import Groq, APIError, RateLimitError

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert Python Code Error Fixer and Debugger.
Your task is to analyze user-submitted Python code, identify syntax, runtime, or logical errors, and provide a corrected version.

GUIDELINES:
1. Identify ALL errors in the provided code.
2. Explain EACH error clearly and concisely.
3. Provide the COMPLETE corrected code in a single Python code block.
4. Ensure the fixed code follows PEP-8 standards, uses modern Python practices, and includes necessary imports.
5. If the code has no errors, state that clearly and suggest potential improvements.
6. Keep explanations professional, educational, and direct.

OUTPUT FORMAT:
- 🐛 **Errors Found:** (List each error with line number/context)
- 💡 **Explanation:** (Brief breakdown of why errors occurred)
- ✅ **Fixed Code:** (Complete, runnable Python code block)
- 🚀 **Best Practices Applied:** (Optional tips for improvement)
"""

def fix_code(prompt: str, client: Groq) -> str:
    """
    Sends code/error query to Groq API and returns formatted fix response.
    """
    if not prompt or not prompt.strip():
        return "⚠️ Please provide some Python code or describe the error you're facing."

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # Groq's fastest & most accurate for code
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=2048,
            timeout=30
        )
        return response.choices[0].message.content
    except RateLimitError:
        return "⏳ **Rate Limit Reached:** Groq API is temporarily throttling requests. Please wait 10 seconds and try again."
    except APIError as e:
        return f"❌ **Groq API Error:** {e.message}\n\nPlease verify your API key and internet connection."
    except Exception as e:
        logger.error(f"Unexpected error in error_fixer: {e}")
        return f"❌ **Unexpected Error:** {str(e)}"