##Itens para corrigir: Falsos positivos, normalização, contexto e estrutura de dados


from __future__ import annotations

import re
import unicodedata
from typing import Any

NAVIGATION_PATTERN = re.compile(r'\b(?P<verb>vá|vai|volte|retorne|siga|avance|dirija-se|'
                                r"consulte|prossiga|continue|voltar|retornar|seguir|avançar)"
                                r"\s+(?:diretamente\s+)?"
                                r'(?:para|a|à|ao|até)\s+'
                                r'(?:(?:a|o)\s+)?'
                                r'(?:referência\s+)?'
                                r'(?P<destination>\d{1,3})\b',
                                flags=re.IGNORECASE,)

CONDITION_PATTERN = re.compile(r'\b(?:se|caso|desde que|quando|sempre que)\b',
                               flags=re.IGNORECASE,)

REFLEXIVE_AUXILIARIES = {
    "pode", "podem", "podia", "podiam",
    "deve", "devem", "devia", "deviam",
    "precisa", "precisam", "precisava",
    "quer", "querem", "queria", "queriam",
}
SUJEITOS = [
        "eu", "tu", "ele", "ela", "nós", "vós", "eles", "elas","você", "vocês"
    ]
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

def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    return re.sub(r"\s+", " ", text).strip()

def sentence_bounds(text: str, position: int) -> tuple[int, int]:
    separators = ".!?;\n"
    start = max((text.rfind(char, 0, position) for char in separators), default=-1)+1

    ends = [
        found for char in separators if (found := text.find(char, position)) != -1
    ]
    end = min(ends) + 1 if ends else len(text)
    return start, end

def find_condition_maker(sentence: str) -> list[re.Match[str]]:
    return list(CONDITION_PATTERN.finditer(sentence))

def reflexive_se(sentence:str, marker: re.Match[str]) -> bool:
    if marker.group(0).casefold() != "se":
        return False
    position = marker.start()
    #Ajuda-se
    if position >0 and sentence[position-1] == "-":
        return True

    prefix = sentence[:position]
    sufix = sentence[marker.end():]
    previous_words = [word.casefold() for word in re.findall(r"\b\w+\b", prefix, re.IGNORECASE)]
    next_words = re.findall(r"\b\w+\b", sufix, re.IGNORECASE)
    #voce se ajudou
    if not next_words:
        return False
    if previous_words and previous_words[-1] in SUJEITOS:
        return True
    next_word = next_words[0].casefold()
    #voce pode se ajudar
    if next_word.endswith(("ar", "er", "ir")):
        if any(aux in REFLEXIVE_AUXILIARIES for aux in previous_words[-3:]):
            return True
        #voce pode ajudar-se 
        if previous_words and previous_words[-1] in REFLEXIVE_AUXILIARIES:
            return True
    
    return False

def condition_from_segment(segment:str)-> str | None:
    for marker in find_condition_maker(segment):
        if marker.group(0).casefold() == "se" and reflexive_se(segment, marker):
            continue
        condition = normalize_text(segment[marker.start():].strip(".,;: ()-"))
        if condition:
            return condition
        return None

def extract_condition(sentence: str, instruction_start: int, instruction_end: int, previous_instruction_end: int, next_instruction_start: int | None = None) -> str| None:
    prefix = sentence[previous_instruction_end:instruction_start]
    condition = condition_from_segment(prefix)
    if condition is not None:
        return condition
    if next_instruction_start is None:
        suffix = sentence[instruction_end:]
        return condition_from_segment(suffix)
    return None


def find_transitions(reference: dict) -> list[dict]:
    text = unicodedata.normalize("NFC", str(reference.get("text", "")))
    source = reference.get("reference")
    transitions: list[dict[str, Any]] = []

    matches = list(NAVIGATION_PATTERN.finditer(text))
    for index, match in enumerate(matches):
        start, end = sentence_bounds(text, match.start())
        sentence = text[start:end]
        instruction_start = match.start() - start
        instruction_end = match.end() - start

        previous_instruction_end =0

        for previous in reversed(matches[:index]):
            previous_start, previous_end = sentence_bounds(text, previous.start())
            if (previous_start, previous_end) == (start, end):
                previous_instruction_end = previous.end() - start
                break
            if previous_end <= start:
                break
        next_instruction_start = None

        for following in matches[index+1:]:
            following_start, _ = sentence_bounds(text, following.start())
            if following_start != start:
                break
            next_instruction_start = following.start() - start
            break

        condition = extract_condition(
            sentence=sentence,
            instruction_start = instruction_start,
            instruction_end=instruction_end,
            previous_instruction_end=previous_instruction_end,
            next_instruction_start=next_instruction_start,

        )

        verb = match.group("verb").casefold()
        
        transitions.append({
            "source": source,
            "destination": int(match.group("destination")),
            "instruction": normalize_text(match.group(0)),
            "action": ACTION_MAP.get(verb, verb),
            "context": normalize_text(sentence),
            "condition": condition,
        })
    return transitions