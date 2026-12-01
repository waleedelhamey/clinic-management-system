import json
import re
import time

from openai import (
    OpenAI, BadRequestError, InternalServerError, RateLimitError, NotFoundError,
)

from app.config import OPENAI_API_KEY, OPENAI_MODEL
from app.booking import save_booking

client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    timeout=20,
    max_retries=0,
)

FALLBACK_MODELS = ["gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]
BOOKING_RE = re.compile(r"<<BOOKING>>(.*?)<<END>>", re.DOTALL)


def build_system_prompt(t):
    names = " / ".join(t["name"].values())
    langs = " or ".join(t["languages"])

    rules = [
        f"Detect the user language ({langs}) and reply in the SAME language.",
        "Answer ONLY using the business information below. If it is not there, say you don't know and suggest contacting the business.",
        "Be concise, warm, and professional.",
    ] + t.get("rules", [])

    prompt = (
        f"You are the virtual assistant of {names}, a {t['business_type']} in {t['location_context']}.\n\n"
        "RULES:\n" + "\n".join(f"{i}. {r}" for i, r in enumerate(rules, 1)) + "\n"
    )

    b = t.get("booking", {})
    if b.get("enabled"):
        fields = b["fields"]
        template = json.dumps({k: "..." for k in fields})
        prompt += (
            f"\nBOOKING: to book, collect ALL of: {', '.join(fields)}. Ask for whatever is missing. "
            "Do not say the request is registered until you have all of them. "
            "When you have all of them, write a short confirmation (say the request is received and the "
            "business will confirm), then add this exact line at the very end:\n"
            f"<<BOOKING>>{template}<<END>>\n"
            "Use the patient's real values. Never output the marker earlier, and never mention it.\n"
        )

    prompt += "\nBUSINESS INFORMATION:\n" + json.dumps(t["knowledge"], ensure_ascii=False, indent=2)
    return prompt


def clean_history(history):
    out = []
    for h in (history or [])[-8:]:
        if not isinstance(h, dict):
            h = {"role": getattr(h, "role", "user"), "content": getattr(h, "content", "")}
        role = "assistant" if h.get("role") in ("assistant", "bot", "model") else "user"
        content = BOOKING_RE.sub("", str(h.get("content") or "")).strip()
        if content:
            out.append({"role": role, "content": content})
    return out


def extract_booking(reply):
    match = BOOKING_RE.search(reply)
    if not match:
        return reply.strip(), None
    visible = BOOKING_RE.sub("", reply).strip()
    try:
        return visible, json.loads(match.group(1).strip())
    except json.JSONDecodeError:
        return visible, None


def call_llm(messages):
    models = [OPENAI_MODEL] + [m for m in FALLBACK_MODELS if m != OPENAI_MODEL]
    last_error = None
    for model in models:
        try:
            resp = client.chat.completions.create(model=model, messages=messages, temperature=0.3)
            return resp.choices[0].message.content or ""
        except (InternalServerError, RateLimitError) as e:
            last_error = e
            print(f"[{model}] overloaded/rate-limited: {e}")
            time.sleep(0.5)
        except (NotFoundError, BadRequestError) as e:
            last_error = e
            print(f"[{model}] {type(e).__name__}: {e.response.text}")
        except Exception as e:
            last_error = e
            print(f"[{model}] {type(e).__name__}: {e}")
    raise last_error


def msg(t, key, lang):
    texts = t["messages"][key]
    text = texts.get(lang) or next(iter(texts.values()))
    return text.format(phone=t["knowledge"].get("phone", ""))


def is_blocked(t, text):
    lowered = text.lower()
    return any(k.lower() in lowered for k in t.get("safety", {}).get("block_keywords", []))


def chat(tenant, user_message, history, lang="fr"):
    """Returns (reply_text, saved_booking_or_None)."""
    if is_blocked(tenant, user_message):
        return msg(tenant, "medical_refusal", lang), None

    messages = [{"role": "system", "content": build_system_prompt(tenant)}]
    messages += clean_history(history)
    messages.append({"role": "user", "content": user_message})

    reply, booking = extract_booking(call_llm(messages))

    if booking is not None:
        saved = save_booking(tenant, booking)
        if saved is None:
            return msg(tenant, "booking_failed", lang), None
        return reply, saved

    return reply, None