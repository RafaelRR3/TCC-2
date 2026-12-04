import json
import logging
import re
from pathlib import Path
from typing import Any

from src.livroJogo.parsing.referencia import split_reference
from src.livroJogo.parsing.transicao import find_transitions

INPUT_PATH = Path("docs/processed")
OUTPUT_PATH = Path("docs/processed")

logging.basicConfig(level=logging.INFO, format= "%(asctime)s - %(levelname)s - %(message)s",)

EVENT_PATTERN = {
    "combat": re.compile(
        r"\b(?:terá que lutar|enfrentar|começa a luta|"
        r"combate|HABILIDADE\s+\d+.*ENERGIA\s+\d+)\b",
        re.IGNORECASE,
    ),
    "attribute_change": re.compile(
        r"\b(?:perde|perder|desconte|acrescente|"
        r"repõe|recupera|ganha|some)\s+"
        r"\d+\s+(?:pontos?\s+de\s+)?"
        r"(?:HABILIDADE|ENERGIA|SORTE|MAGIA)\b",
        re.IGNORECASE,
    ),
    "dice_test": re.compile(
        r"\b(?:jogue|jogar)\s+(?:um|dois|três|1|2|3)\s+dado"
        r"|\bresultado\s+(?:do|de)\s+dado\b",
        re.IGNORECASE,
    ),
    "luck_test": re.compile(
        r"\bteste\s+(?:a\s+)?sorte\b",
        re.IGNORECASE,
    ),
    "magic": re.compile(
        r"\b(?:encanto|encantamento|magia)\b",
        re.IGNORECASE,
    ),
    "item": re.compile(
        r"\b(?:mochila|inventário|provisões|poção|frasco|espada|chave|amuleto)\b",
        re.IGNORECASE,
    ),
    "choice": re.compile(
        r"\b(?:você pode|você tentará|escolha|qual é a sua resposta|ou)\b",
        re.IGNORECASE,
    ),
    "terminal": re.compile(
        r"\b(?:FIM|falhou na sua missão| missão foi cumprida| tesouro.*seu)\b",
        re.IGNORECASE,
    )
}

def normalize_pages(extracted_data: dict) -> list[dict]:
    raw_pages = extracted_data.get("pages")
    if not isinstance(raw_pages, list):
        raise ValueError("O campo 'pages' deve ser uma lista de dicionários.")

    pages: list[dict[str, Any]] = []
    for index, page in enumerate(raw_pages, start=1):
        if not isinstance(page, dict):
            logging.warning("Formato inválido para a página %d", index)
            continue
        number = page.get("number", page.get("page", index))
        text = page.get("text", "")
        pages.append({"number": number, "text": str(text) if text is not None else ""})
    return pages

def classify_events(text: str) -> list[str]:
    normalized_text = str(text)
    return [
        event_type for event_type, pattern in EVENT_PATTERN.items() if pattern.search(normalized_text)
    ]

def parse_book(extracted_data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(extracted_data, dict):
        raise ValueError("O campo 'extracted_data' deve ser um dicionário.")
    pages = normalize_pages(extracted_data)
    references = split_reference(pages)

    parsed_references: list[dict[str, Any]] = []

    for reference in references:
        transitions = find_transitions(reference)
        events = classify_events(reference["text"])

        parsed_references.append({
            "reference": reference["reference"],
            "pages": reference["pages"],
            "text": reference["text"],
            "events": events,
            "transitions": transitions,
        })
    return {
        "source_file": extracted_data.get("source_file"),
        "total_references": len(parsed_references),
        "references": parsed_references,
    }

def parse_file(json_path: Path) -> dict[str, Any] | None:
    try:
        extracted_data = json.loads(
            json_path.read_text(encoding="utf-8")
        )
        parsed_data = parse_book(extracted_data)
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        logging.error("Falha ao ler %s: %s", json_path.name, exc)
        return None

    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_PATH / f"{json_path.stem}_parsed.json"
    try:
        output_path.write_text(
            json.dumps(parsed_data, ensure_ascii=False, indent=2),
            encoding = "utf-8",
        )
    except (OSError, json.JSONDecodeError) as exc:
        logging.error("Falha ao escrever %s: %s", output_path.name, exc)
        return None

    logging.info("%s: %d referências interpretadas", json_path.name, parsed_data["total_references"])

    return parsed_data


def main() -> None:
    if not INPUT_PATH.exists():
        logging.error("O diretório de entrada não existe: %s", INPUT_PATH)
        return

    json_files = sorted(
        path for path in INPUT_PATH.glob("*.json")
        if not path.name.endswith(("_report.json", "_parsed.json"))
    )

    if not json_files:
        logging.error("Nenhum JSON de extração encontrado em %s", INPUT_PATH)
        return

    for json_path in json_files:
        parse_file(json_path)

if __name__ == "__main__":
    main()