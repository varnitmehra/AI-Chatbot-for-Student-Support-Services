
import os
import re

from google import genai
from google.genai import types


# --------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

# Load .env automatically if python-dotenv is installed.
# The program will still run if python-dotenv is unavailable.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

NOT_FOUND = "NOT_FOUND"

UNKNOWN_REPLY = (
    "I don't have that information yet. I've noted your question for the admin. "
    "For urgent matters, please contact the college office."
)

SERVICE_ERROR = (
    "I'm unable to connect to the AI service right now. "
    "Please try again shortly."
)

SUPPORT_REPLY = (
    "I'm really sorry you're going through this. Please talk to someone now: "
    "your college counsellor, a person you trust, or Tele-MANAS on 14416 "
    "(free, 24x7). If you are in immediate danger, call 112."
)

DISTRESS = re.compile(
    r"suicid|kill myself|end my life|self.?harm|hurt myself|want to die",
    re.IGNORECASE
)

STOPWORDS = set(
    "a an the is are am was be do does did how what when where which who why "
    "can could i my me we our you your to of for in on at and or it this "
    "that there".split()
)


# --------------------------------------------------
# DATABASE ROW HELPER
# --------------------------------------------------

def get_value(item, field, default=""):
    """
    Safely reads a value from:
    - sqlite3.Row
    - Python dictionaries
    - Other mapping-like objects

    Avoids the sqlite3.Row .get() error.
    """

    if item is None:
        return default

    try:
        return item[field]
    except (KeyError, IndexError, TypeError):
        pass

    try:
        return item.get(field, default)
    except (AttributeError, TypeError):
        return default


# --------------------------------------------------
# TEXT PROCESSING
# --------------------------------------------------

def words(text):
    """Convert text into useful lowercase keywords."""

    if text is None:
        return set()

    return (
        set(re.findall(r"[a-z0-9]+", str(text).lower()))
        - STOPWORDS
    )


# --------------------------------------------------
# FAQ KEYWORD MATCHING
# --------------------------------------------------

def keyword_answer(question, faqs):
    """
    Backup FAQ matching if Gemini is unavailable.
    Works with sqlite3.Row and dictionaries.
    """

    asked = words(question)

    if not asked:
        return None

    best_answer = None
    best_score = 0.0

    for faq in faqs:
        faq_question = get_value(faq, "question", "")
        faq_answer = get_value(faq, "answer", "")

        known = words(faq_question)

        if not known or not faq_answer:
            continue

        overlap = len(asked & known) / len(asked | known)

        if overlap > best_score:
            best_score = overlap
            best_answer = faq_answer

    if best_score >= 0.25:
        return str(best_answer)

    return None


# --------------------------------------------------
# FORMAT FAQ INFORMATION
# --------------------------------------------------

def format_faqs(faqs):
    """Prepare FAQ database records for Gemini."""

    formatted = []

    for faq in faqs:
        category = get_value(faq, "category", "General")
        question = get_value(faq, "question", "")
        answer = get_value(faq, "answer", "")

        if question and answer:
            formatted.append(
                f"[{category}] Q: {question} A: {answer}"
            )

    if not formatted:
        return "No FAQs are currently available."

    return "\n".join(formatted)


# --------------------------------------------------
# BUILD CHAT HISTORY
# --------------------------------------------------

def format_history(history):
    """
    Convert previous chat records into Gemini content.
    Supports sqlite3.Row and dictionaries.
    """

    contents = []

    for chat in history or []:
        old_question = get_value(chat, "question", "")
        old_answer = get_value(chat, "answer", "")

        if old_question:
            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part(text=str(old_question))]
                )
            )

        if old_answer:
            contents.append(
                types.Content(
                    role="model",
                    parts=[types.Part(text=str(old_answer))]
                )
            )

    return contents


# --------------------------------------------------
# GEMINI AI RESPONSE
# --------------------------------------------------

def gemini_answer(question, faqs, history):
    """
    Generate a response using Gemini.
    College-specific information must come from FAQs.
    """

    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("MODEL_NAME")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing from the environment."
        )

    if not model_name:
        raise ValueError(
            "MODEL_NAME is missing from the environment."
        )

    faq_information = format_faqs(faqs)

    system_instruction = f"""
You are a helpful college student support assistant.

Follow these rules carefully:

1. Answer briefly, clearly and politely.
2. Use the college FAQs below for college-specific questions.
3. Never invent college dates, fees, rules, contact details or policies.
4. You may answer general educational questions using your knowledge.
5. You may respond normally to greetings and thank-you messages.
6. If a college-specific question cannot be answered from the FAQs,
   reply with exactly: {NOT_FOUND}
7. If a student appears distressed or unsafe, provide this support message:
   {SUPPORT_REPLY}

COLLEGE FAQ INFORMATION:

{faq_information}
"""

    contents = format_history(history)

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part(text=str(question))]
        )
    )

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model_name,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.3
        )
    )

    reply = getattr(response, "text", None)

    if not reply or not str(reply).strip():
        raise ValueError("Gemini returned an empty response.")

    return str(reply).strip()


# --------------------------------------------------
# MAIN FUNCTION USED BY app.py
# --------------------------------------------------

def get_answer(question, faqs, history):
    """
    Main chatbot function.

    Returns:
        (reply, was_unanswered)

    This keeps the same return format expected by app.py.
    """

    try:
        question = str(question).strip() if question else ""

        if not question:
            return "Please enter a question.", False

        # Convert to list so FAQ records can be reused safely.
        faqs = list(faqs or [])
        history = list(history or [])

        # Handle distress messages immediately.
        if DISTRESS.search(question):
            return SUPPORT_REPLY, False

        # Try Gemini first.
        try:
            reply = gemini_answer(
                question=question,
                faqs=faqs,
                history=history
            )

            if NOT_FOUND in reply:
                return UNKNOWN_REPLY, True

            return reply, False

        except Exception as error:
            # Print the actual error in the Flask terminal.
            print("Gemini error:", repr(error))

            # Try matching an existing FAQ as a backup.
            backup = keyword_answer(question, faqs)

            if backup:
                return (
                    backup
                    + "\n\n(Backup answer: the AI service is unavailable.)"
                ), False

            return SERVICE_ERROR, False

    except Exception as error:
        print("Chatbot error:", repr(error))
        return SERVICE_ERROR, False
