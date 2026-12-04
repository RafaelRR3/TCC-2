import json
import logging
from pathlib import Path

import pymupdf

INPUT_PATH = Path("docs/raw")
OUTPUT_PATH = Path("docs/processed")

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)

def extrair_pdf(pdf_path: Path) -> dict:
    
    logging.info("Lendo %s", pdf_path.name)

    pages = []
    empty_pages = []
    suspicious_pages = []

    try:
        with pymupdf.open(pdf_path) as pdf:
            metadata = pdf.metadata or {}
            total_pages = len(pdf)

            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text", sort=True).strip()

                page_data = {
                    "page": page_number,
                    "text": text,
                    "char_count": len(text),
                }
                pages.append(page_data)

                if not text:
                    empty_pages.append(page_number)

                if "\ufffd" in text or "\x00" in text:
                    suspicious_pages.append(page_number)

                logging.debug(
                    "Página %d: %d caracteres",
                    page_number,
                    len(text),
                )
    except (pymupdf.FileDataError, RuntimeError, OSError) as exc:
        logging.error("Falha ao processar %s: %s", pdf_path.name, exc)
        return {
            "file": pdf_path.name,
            "status": "error",
            "error": str(exc)
        }

    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    full_text = "\n\n".join(
        f"=====Página {page['page']}=========\n{page['text']}"
        for page in pages
    )

    txt_path = OUTPUT_PATH / f"{pdf_path.stem}.txt"
    txt_path.write_text(full_text, encoding='utf-8')

    json_path = OUTPUT_PATH / f"{pdf_path.stem}.json"
    json_data = {
        "source_file": pdf_path.name,
        "metadata": metadata,
        "total_pages": total_pages,
        "pages": pages,
    }
    json_path.write_text(
        json.dumps(json_data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    report = {
        "file": pdf_path.name,
        "status": "success",
        "total_pages": total_pages,
        "total_characters": sum(p['char_count'] for p in pages),
        "empty_pages": empty_pages,
        "suspicious_pages": suspicious_pages,
        "txt_output": str(txt_path),
        "json_output": str(json_path),
        "warning":(
            "Verificar as páginas vazias"
            if empty_pages
            else None
        )
    }

    report_path = OUTPUT_PATH / f"{pdf_path.stem}_report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    logging.info("Concluído com %d páginas, %d caracteres e %d páginas vazias.", total_pages, report['total_characters'], len(empty_pages))

    return report

def main() -> None:
    if not INPUT_PATH.exists():
        logging.error("O caminho do input não existe: %s", INPUT_PATH)
        return

    pdf_sort = sorted(INPUT_PATH.glob("*.pdf"))

    if not pdf_sort:
        logging.error("PDF não existe no diretório %s", INPUT_PATH)
        return

    results = [extrair_pdf(pdf) for pdf in pdf_sort]

    successful = sum(result.get("status") == "success" for result in results)

    logging.info(
        "Processamento completo: %d de %d PDFs processados",
        successful,
        len(pdf_sort),
    )

if __name__ == "__main__":
    main()

