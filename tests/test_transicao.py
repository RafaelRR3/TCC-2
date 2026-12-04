from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest


def load_transicao_module() -> ModuleType:
    """Carrega o módulo atual, mesmo que ele ainda esteja com nome versionado."""
    project_root = Path(__file__).resolve().parents[1]

    candidates = (
        project_root / "src"/ "livroJogo" / "parsing" / "transicao.py",
    )

    module_path = next((path for path in candidates if path.exists()), None)

    if module_path is None:
        raise FileNotFoundError(
            "Não encontrei transicao.py nem transicao(10).py na raiz do projeto."
        )

    spec = importlib.util.spec_from_file_location("transicao_under_test", module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Não foi possível carregar o módulo: {module_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


transicao = load_transicao_module()
find_transitions = transicao.find_transitions


@pytest.mark.parametrize(
    ("text", "destination", "action"),
    [
        ("Vá para 261.", 261, "seguir"),
        ("Vá diretamente para 261.", 261, "seguir"),
        ("Retorne para 20.", 20, "retornar"),
        ("Siga para 230.", 230, "seguir"),
        ("Vá para a referência 120.", 120, "seguir"),
        ("Vá diretamente para a referência 120.", 120, "seguir"),
        ("Vá para o 120.", 120, "seguir"),
        ("Vai para 120.", 120, "seguir"),
    ],
)
def test_recognizes_navigation_instructions(
    text: str, destination: int, action: str
) -> None:
    result = find_transitions({"reference": 10, "text": text})

    assert len(result) == 1
    assert result[0]["destination"] == destination
    assert result[0]["action"] == action


def test_extracts_source_and_instruction_fields() -> None:
    result = find_transitions(
        {"reference": 42, "text": "Vá diretamente para a referência 120."}
    )

    assert len(result) == 1
    transition = result[0]

    assert transition["source"] == 42
    assert transition["destination"] == 120
    assert transition["instruction"] == "Vá diretamente para a referência 120"
    assert transition["action"] == "seguir"


def test_extracts_condition_before_navigation() -> None:
    result = find_transitions(
        {"reference": 10, "text": "Se possuir a chave, vá para 120."}
    )

    assert len(result) == 1
    assert result[0]["destination"] == 120
    assert result[0]["condition"] == "Se possuir a chave"


def test_keeps_sentence_as_context_and_raw_text() -> None:
    text = "Você encontra uma chave. Se possuir a chave, vá para 120."
    result = find_transitions({"reference": 10, "text": text})

    assert len(result) == 1
    assert result[0]["context"] == " Se possuir a chave, vá para 120."
    assert result[0]["raw_text"] == result[0]["context"]


def test_finds_more_than_one_transition_in_different_sentences() -> None:
    text = "Vá para 120. Depois, retorne para 35."
    result = find_transitions({"reference": 10, "text": text})

    assert [item["destination"] for item in result] == [120, 35]
    assert [item["action"] for item in result] == ["seguir", "retornar"]


def test_returns_empty_list_when_there_is_no_navigation() -> None:
    result = find_transitions(
        {"reference": 10, "text": "Você encontra uma chave sobre a mesa."}
    )

    assert result == []


def test_returns_empty_list_for_empty_text() -> None:
    assert find_transitions({"reference": 10, "text": ""}) == []


def test_does_not_treat_narrative_as_navigation() -> None:
    result = find_transitions(
        {
            "reference": 10,
            "text": "Você vai para a floresta e encontra uma criatura.",
        }
    )

    assert result == []



def test_preserves_multiple_condition_markers() -> None:
    result = find_transitions(
        {
            "reference": 10,
            "text": (
                "Se possuir a chave, e caso tenha a espada, vá para 120."
            ),
        }
    )

    assert len(result) == 1
    assert result[0]["condition"] == (
        "Se possuir a chave, e caso tenha a espada"
    )


@pytest.mark.parametrize(
    ("text", "expected_condition"),
    [
        (
            "Se possuir a chave, vá para 120.",
            "Se possuir a chave",
        ),
        (
            "Se possuir a chave, e caso tenha a espada, vá para 120.",
            "Se possuir a chave, e caso tenha a espada",
        ),
        (
            "Caso tenha uma poção, quando estiver ferido, vá para 120.",
            "Caso tenha uma poção, quando estiver ferido",
        ),
    ],
)
def test_extracts_multiple_conditions(
    text: str, expected_condition: str
) -> None:
    result = find_transitions({"reference": 10, "text": text})

    assert len(result) == 1
    assert result[0]["condition"] == expected_condition