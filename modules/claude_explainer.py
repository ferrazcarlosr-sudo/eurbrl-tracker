import hashlib
import json
import os
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, CLAUDE_MAX_TOKENS, CACHE_FILE


def _get_cache_key(event: dict) -> str:
    raw = f"{event['date']}_{event['from_rate']}_{event['to_rate']}_{event['pct_change']}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def _load_cache() -> dict:
    if not os.path.exists(CACHE_FILE):
        return {}
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_cache(cache: dict) -> None:
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)


def _build_prompt(event: dict) -> str:
    direction = "subiu" if event["direction"] == "up" else "caiu"
    return (
        f"Em {event['month_name']} de {event['year']}, a taxa de câmbio EUR/BRL {direction} "
        f"de R$ {event['from_rate']:.4f} para R$ {event['to_rate']:.4f} "
        f"({event['pct_change']:+.2f}%).\n\n"
        "Explique em 2 a 3 parágrafos curtos quais foram os principais fatores econômicos, "
        "políticos ou globais que causaram essa variação significativa no câmbio Euro/Real neste período. "
        "Seja objetivo e baseie-se em eventos reais conhecidos desse mês/ano."
    )


def get_explanation(event: dict) -> str:
    if not ANTHROPIC_API_KEY or ANTHROPIC_API_KEY == "sua_chave_aqui":
        return "Configure a ANTHROPIC_API_KEY no arquivo .env para ver as explicações geradas por IA."

    cache = _load_cache()
    key   = _get_cache_key(event)

    if key in cache:
        return cache[key]

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        message = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=CLAUDE_MAX_TOKENS,
            messages=[{"role": "user", "content": _build_prompt(event)}],
        )
        explanation = message.content[0].text
    except Exception as e:
        return f"Não foi possível obter explicação: {e}"

    cache[key] = explanation
    _save_cache(cache)
    return explanation


def explain_all_events(events: list) -> list:
    for event in events:
        event["explanation"] = get_explanation(event)
    return events
