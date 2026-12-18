import json
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from openai import APIError, OpenAI
from pydantic import BaseModel, Field, ValidationError

load_dotenv(Path(__file__).resolve().parent / ".env")

MODEL = "qwen/qwen3.8-27b"
BASE_URL = "https://api.groq.com/openai/v1"

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise RuntimeError("Brak GROQ_API_KEY w pliku .env")

client = OpenAI(
    api_key=api_key,
    base_url=BASE_URL,
)

CLASSIFIER_SYSTEM_PROMPT = """Jesteś klasyfikatorem zgłoszeń błędów.
Przypisz zgłoszenie do dokładnie jednej kategorii z listy:
frontend, backend, database, infrastructure, other.
Zwróć wyłącznie samą nazwę kategorii (jednym słowem), bez żadnego dodatkowego komentarza."""

BUG_ANALYSIS_SYSTEM_PROMPT = """Jesteś analizatorem zgłoszeń błędów.
Zwróć odpowiedź wyłącznie jako poprawny obiekt JSON z dokładnie trzema polami:
- "component": jedna z wartości: "frontend", "backend", "database", "infrastructure", "other"
- "severity": jedna z wartości: "low", "medium", "high"
- "summary": krótkie (1 zdanie) podsumowanie problemu po polsku.

Nie wymyślaj informacji, których nie ma w zgłoszeniu."""


class BugAnalysis(BaseModel):
    component: Literal["frontend", "backend", "database", "infrastructure", "other"]
    severity: Literal["low", "medium", "high"]
    summary: str = Field(min_length=1)


def first_request() -> None:
    prompt_1 = "Podaj 3 możliwe przyczyny błędu HTTP 500."
    response_1 = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt_1}],
        reasoning_effort="none",
        max_completion_tokens=120,
    )
    print("Prompt 1:", prompt_1)
    print("Odpowiedź 1:")
    print(response_1.choices[0].message.content)
    print()

    prompt_2 = "Wyjaśnij w 2 zdaniach, czym różni się błąd HTTP 401 od HTTP 403."
    response_2 = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt_2}],
        reasoning_effort="none",
        max_completion_tokens=120,
    )
    print("Prompt 2:", prompt_2)
    print("Odpowiedź 2:")
    print(response_2.choices[0].message.content)


def task2_system_and_user() -> None:
    sample_report = "Po aktualizacji aplikacji przy zapisie profilu API zwraca błąd 500."

    response_without_system = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": sample_report}],
        reasoning_effort="none",
        max_completion_tokens=100,
    )
    print("Zgłoszenie przykładowe:", sample_report)
    print("Odpowiedź BEZ instrukcji systemowej:")
    print(response_without_system.choices[0].message.content)
    print()

    reports = [
        sample_report,
        "Przycisk 'Zapisz' w formularzu edycji konta nie reaguje na kliknięcie w przeglądarce Firefox.",
        "Zapytanie SQL generujące raport miesięczny przekracza timeout z powodu braku indeksu w tabeli zamówień.",
    ]

    for idx, report in enumerate(reports, start=1):
        response_with_system = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": CLASSIFIER_SYSTEM_PROMPT},
                {"role": "user", "content": report},
            ],
            reasoning_effort="none",
            max_completion_tokens=100,
        )
        print(f"Zgłoszenie {idx} (z instrukcją systemową): {report}")
        print("Kategoria:", response_with_system.choices[0].message.content)


def task3_json_response() -> dict:
    sample_report = "Po aktualizacji aplikacji przy zapisie profilu API zwraca błąd 500."
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": BUG_ANALYSIS_SYSTEM_PROMPT},
            {"role": "user", "content": sample_report},
        ],
        reasoning_effort="none",
        max_completion_tokens=200,
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content or ""
    print("Surowy JSON:")
    print(content)

    data = json.loads(content)
    print("Odczytane pola:")
    print("component:", data["component"])
    print("severity:", data["severity"])
    print("summary:", data["summary"])
    return data


def task4_pydantic_validation(valid_data: dict) -> None:
    valid_analysis = BugAnalysis.model_validate(valid_data)
    print("Poprawna walidacja BugAnalysis:")
    print(valid_analysis)
    print()

    invalid_data = {
        "component": "mobile",
        "severity": "CRITICAL",
        "summary": "",
    }
    print("Test błędnych danych:", invalid_data)
    try:
        BugAnalysis.model_validate(invalid_data)
    except ValidationError as exc:
        print("Odrzucono błędne dane (ValidationError):")
        print(exc)


def analyze_bug_report(text: str) -> BugAnalysis:
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": BUG_ANALYSIS_SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            reasoning_effort="none",
            max_completion_tokens=200,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Pusta odpowiedź z API")
        data = json.loads(content)
        return BugAnalysis.model_validate(data)
    except APIError as exc:
        print(f"Błąd API: {exc}")
        raise
    except json.JSONDecodeError as exc:
        print(f"Błąd parsowania JSON: {exc}")
        raise
    except ValidationError as exc:
        print(f"Błąd walidacji danych (BugAnalysis): {exc}")
        raise


def task5_analyze_reports() -> None:
    reports = [
        "Po aktualizacji aplikacji przy zapisie profilu API zwraca błąd 500.",
        "Na stronie logowania przycisk 'Zaloguj' jest ucięty na ekranach mobilnych.",
        "Migracja bazy danych zatrzymała się z powodu blokady tabeli users.",
    ]

    for idx, report in enumerate(reports, start=1):
        analysis = analyze_bug_report(report)
        print(f"Zgłoszenie {idx}: {report}")
        print(
            f"Wynik -> component={analysis.component}, "
            f"severity={analysis.severity}, summary={analysis.summary}"
        )


if __name__ == "__main__":
    print("=== ZADANIE 1 ===")
    first_request()
    print("\n=== ZADANIE 2 ===")
    task2_system_and_user()
    print("\n=== ZADANIE 3 ===")
    parsed_json = task3_json_response()
    print("\n=== ZADANIE 4 ===")
    task4_pydantic_validation(parsed_json)
    print("\n=== ZADANIE 5 ===")
    task5_analyze_reports()
