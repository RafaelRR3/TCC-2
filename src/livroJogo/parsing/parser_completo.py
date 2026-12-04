"""Detecção de transições entre referências de livros-jogo."""

from __future__ import annotations

import re

# Verbos e construções de navegação encontrados nos livros em português.
NAVIGATION_PATTERN = re.compile(
    r"\b(?P<verb>vá|vai|volte|retorne|siga|avance|dirija-se|"
    r"consulte|prossiga|continue|voltar|retornar|seguir|avançar)"
    r"\s+(?:diretamente\s+)?"
    r"(?:para|a|à|ao|até)\s+"
    r"(?:(?:a|o)\s+)?"
    r"(?:referência\s+)?"
    r"(?P<destination>\d{1,3})\b",
    flags=re.IGNORECASE,
)

CONDITION_PATTERN = re.compile(
    r"\b(?:se|caso|desde que|quando|sempre que)\b",
    flags=re.IGNORECASE,
)

ACTION_MAP = {
    "vá": "seguir",
    "vai": "seguir",
    "volte": "voltar",
    "voltar": "voltar",
    "retorne": "retornar",
    "retornar": "retornar",
    "siga": "seguir",
    "seguir": "seguir",
    "avance": "avançar",
    "avançar": "avançar",
    "dirija-se": "dirigir-se",
    "consulte": "consultar",
    "prossiga": "prosseguir",
    "continue": "continuar",
}


def _sentence_bounds(text: str, position: int) -> tuple[int, int]:
    """Encontra o trecho da frase que contém a posição indicada."""
    separators = ".!?;\n"
    start = max((text.rfind(char, 0, position) for char in separators), default=-1) + 1

    ends = [
        found
        for char in separators
        if (found := text.find(char, position)) != -1
    ]
    end = min(ends) + 1 if ends else len(text)
    return start, end


def _extract_condition(sentence: str, instruction_start: int) -> str | None:
    """
    Extrai uma condição explícita antes da instrução de navegação.

    Ex.: "Se você tiver sorte, vá para 279." -> "Se você tiver sorte".
    """
    prefix = sentence[:instruction_start].strip(" ,:-")
    matches = list(CONDITION_PATTERN.finditer(prefix))
    if not matches:
        return None

    # Considera a condição mais próxima da instrução, evitando capturar
    # condições de frases anteriores.
    condition_start = matches[-1].start()
    condition = prefix[condition_start:].strip(" ,:-")
    return condition or None


def find_transitions(reference: dict) -> list[dict]:
    """
    Localiza destinos e preserva o contexto textual de cada transição.

    Entrada esperada: {"reference": int, "text": str}
    """
    text = str(reference.get("text", ""))
    source = reference.get("reference")
    transitions: list[dict] = []

    for match in NAVIGATION_PATTERN.finditer(text):
        start, end = _sentence_bounds(text, match.start())
        sentence = text[start:end].strip()
        instruction = match.group(0).strip()
        verb = match.group("verb").casefold()
        condition = _extract_condition(sentence, match.start() - start)

        transitions.append(
            {
                "source": source,
                "destination": int(match.group("destination")),
                "instruction": instruction,
                "action": ACTION_MAP.get(verb, verb),
                "condition": condition,
                "context": sentence,
                # Mantido por compatibilidade com o formato anterior.
                "context_text": condition,
                "raw_text": sentence,
            }
        )

    return transitions

