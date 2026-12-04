from __future__ import annotations

import logging
import re
import unicodedata
from collections.abc import Iterable

logger = logging.getLogger(__name__)

REFERENCE_LINE = re.compile(r"^\s*(\d{1,3})\s*[.]?\s*$")

KNOWN_START_MARKERS = (
    re.compile(r"^\s*HISTÓRIA\s*$", re.IGNORECASE),
    re.compile(r"^\s*O Feiticeiro da Montanha de Fogo\s*$", re.IGNORECASE),
)

def normalize(value: str) -> str:
    """Normaliza o texto para facilitar a comparação."""
    value = unicodedata.normalize("NFKD", value)
    value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", value).strip().casefold()

def page_numbers(page: dict, fallback:int) -> int:
    value = page.get("number", page.get("page", fallback))
    try:
        return int(value)
    except (TypeError, ValueError):
        logger.warning("Número de página inválido: %s", value)
        return fallback

def find_start_position(pages: list[dict], start_marker: str | re.Pattern[str] | None) -> tuple[int, int] | None:
    matches: list[tuple[int, int]] = []
    for page_index, page in enumerate(pages):
        lines = str(page.get("text", "")).splitlines()
        for line_index, line in enumerate(lines):
            candidate = line.strip()
            if isinstance(start_marker, str):
                found = normalize(candidate) == normalize(start_marker)
            elif isinstance(start_marker, re.Pattern):
                found = start_marker.fullmatch(candidate) is not None
            else:
                found = any(
                    pattern.fullmatch(candidate) is not None
                    for pattern in KNOWN_START_MARKERS
                )
            if found:
                matches.append((page_index, line_index))

    if matches:
        return matches[-1]
    if start_marker is not None:
        raise ValueError(f"Marcador de início não encontrado: {start_marker}")

    logger.warning("Nenhum marcador de início conhecido encontrado. Iniciando do início do texto.")
    return None

def split_reference(pages: Iterable[dict], start_marker: str | re.Pattern[str] | None = None) -> list[dict]:
    """
    Função usada para dividir o texto em seções numeradas    
    """

    pagesS = list(pages)
    start_position = find_start_position(pagesS, start_marker)
    referencias: list[dict] = []
    current: dict | None = None

    def save_current() -> None:
        nonlocal current
        if current is None:
            return
        content = "\n".join(current.pop("_lines")).strip()
        if content:
            current["text"] = content
            referencias.append(current)
        else:
            logger.debug("Referência %s não possui conteúdo e será ignorada.", current["reference"])
        current = None

    for page_index, page in enumerate(pagesS):
        page_number = page_numbers(page, page_index + 1)
        lines = str(page.get("text", "")).splitlines()
        first_line = 0
        if start_position is not None:
            marker_page, marker_line = start_position
            if page_index < marker_page:
                continue
            if page_index == marker_page:
                first_line = marker_line + 1

        for line in lines[first_line:]:
            match = REFERENCE_LINE.fullmatch(line)

            if match:
                save_current()
                current = {
                    "reference": int(match.group(1)),
                    "pages": [page_number],
                    "_lines": [],
                }
                continue
            if current is not None:
                current["_lines"].append(line)
                if page_number not in current["pages"]:
                    current["pages"].append(page_number)

    save_current()

    return referencias