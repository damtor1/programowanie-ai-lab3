# Zajęcia 3 - odpowiedzi

## Zadanie 1
**Prompt 1 i wynik:**
- Prompt: `Podaj 3 możliwe przyczyny błędu HTTP 500.`
- Wynik (`max_completion_tokens=120`):
  > Błąd HTTP 500 (ang. *Internal Server Error*) jest ogólnym komunikatem sygnalizującym, że serwer napotkał nieoczekiwaną sytuację lub problem, który uniemożliwia mu wykonanie żądania. Ponieważ komunikat ten jest celowo ogólny (by nie ujawniać szczegółów technicznych zewnętrznych użytkownikom), jego przyczyna może być bardzo różnorodna.
  >
  > Oto 3 najczęstsze i najbardziej prawdopodobne przyczyny tego błędu:
  >
  > 1. **

**Prompt 2 i wynik:**
- Prompt: `Wyjaśnij w 2 zdaniach, czym różni się błąd HTTP 401 od HTTP 403.`
- Wynik (`max_completion_tokens=120`):
  > Błąd 401 (Unauthorized) oznacza, że użytkownik nie świadczył jeszcze o swojej tożsamości lub dane uwierzytelniające są nieprawidłowe, więc serwer żąda podania poprawnych poświadczeń. Błąd 403 (Forbidden) natomiast sygnalizuje, że tożsamość użytkownika została już poprawnie zweryfikowana, ale nie ma on uprawnień do dostępu do żądanego zasobu.

**Krótka różnica między odpowiedziami:**
Pierwszy prompt prosił o wymienienie 3 przyczyn wraz z opisem, przez co odpowiedź była zbyt rozbudowana i została ucięta przy limicie `max_completion_tokens=120`. Drugi prompt narzucał zwięzłą formę („w 2 zdaniach”), dzięki czemu model zmieścił pełną i konkretną odpowiedź w tym samym limicie tokenów.

---

## Zadanie 2
**Własna instrukcja systemowa:**
```text
Jesteś klasyfikatorem zgłoszeń błędów.
Przypisz zgłoszenie do dokładnie jednej kategorii z listy:
frontend, backend, database, infrastructure, other.
Zwróć wyłącznie samą nazwę kategorii (jednym słowem), bez żadnego dodatkowego komentarza.
```

**Wynik bez instrukcji systemowej:**
Dla zgłoszenia `"Po aktualizacji aplikacji przy zapisie profilu API zwraca błąd 500."` model odpowiedział opisowo jak w czacie (wyjaśnił znaczenie błędu 500 i zaczął wypisywać kroki diagnostyczne, ucięte przez limit 100 tokenów).

**Wynik z instrukcją systemową:**
1. `"Po aktualizacji aplikacji przy zapisie profilu API zwraca błąd 500."` -> `backend`
2. `"Przycisk 'Zapisz' w formularzu edycji konta nie reaguje na kliknięcie w przeglądarce Firefox."` -> `frontend`
3. `"Zapytanie SQL generujące raport miesięczny przekracza timeout z powodu braku indeksu w tabeli zamówień."` -> `database`

**Krótki wniosek:**
Bez instrukcji `system` model odpisuje jak zwykły czat i zaczyna wyjaśniać błąd 500. Z instrukcją zwraca od razu samą nazwę kategorii, bez dodatkowego tekstu.

---

## Zadanie 3
**Przykładowy JSON:**
```json
{
  "component": "backend",
  "severity": "high",
  "summary": "Po aktualizacji aplikacji zapis profilu wynika w błąd statusu 500 zwrotny z API."
}
```

**Czy `json.loads()` zadziałał?**
Tak, `json.loads()` poprawnie sparsował odpowiedź modelu do słownika Pythona (`dict`).

**Odczytane pola:**
- `component`: `backend`
- `severity`: `high`
- `summary`: `Po aktualizacji aplikacji zapis profilu wynika w błąd statusu 500 zwrotny z API.`

---

## Zadanie 4
**Definicja `BugAnalysis`:**
```python
class BugAnalysis(BaseModel):
    component: Literal["frontend", "backend", "database", "infrastructure", "other"]
    severity: Literal["low", "medium", "high"]
    summary: str = Field(min_length=1)
```

**Przykład poprawnej walidacji:**
Dla danych z zadania 3 `BugAnalysis.model_validate(valid_data)` zwróciło poprawny obiekt:
`component='backend' severity='high' summary='Po aktualizacji aplikacji zapis profilu wynika w błąd statusu 500 zwrotny z API.'`

**Przykład odrzuconych danych / `ValidationError`:**
Dla danych wejściowych `{"component": "mobile", "severity": "CRITICAL", "summary": ""}` walidacja została odrzucona wyjątkiem `ValidationError` z 3 błędami:
- `component`: wartość `'mobile'` spoza dozwolonego zbioru `Literal` (`literal_error`)
- `severity`: wartość `'CRITICAL'` spoza dozwolonego zbioru `Literal` (`literal_error`)
- `summary`: pusty napis naruszający `min_length=1` (`string_too_short`)

---

## Zadanie 5
**Trzy przykładowe zgłoszenia i wyniki:**
1. `"Po aktualizacji aplikacji przy zapisie profilu API zwraca błąd 500."`
   - `component='backend'`, `severity='high'`, `summary='Po aktualizacji aplikacji zapis profilu kończy się błędem 500 zwracanym przez API.'`
2. `"Na stronie logowania przycisk 'Zaloguj' jest ucięty na ekranach mobilnych."`
   - `component='frontend'`, `severity='medium'`, `summary='Przycisk logowania jest ucięty na ekranach mobilnych.'`
3. `"Migracja bazy danych zatrzymała się z powodu blokady tabeli users."`
   - `component='database'`, `severity='high'`, `summary='Migracja bazy danych została przerwana z powodu blokady tabeli users.'`

**Jakie błędy obsługuje finalna funkcja:**
- `APIError` – błędy komunikacji / odpowiedzi po stronie API GroqCloud (loguje komunikat i przekazuje wyjątek dalej przez `raise`).
- `ValueError` – funkcja rzuca `ValueError` przy pustej odpowiedzi z modelu (`content` równe `None` lub pusty ciąg).
- `json.JSONDecodeError` – odpowiedź, której nie da się sparsować jako JSON (loguje komunikat i przekazuje wyjątek dalej przez `raise`).
- `ValidationError` – poprawny JSON niespełniający kontraktu `BugAnalysis` (loguje komunikat i przekazuje wyjątek dalej przez `raise`).

**Krótki wniosek:**
Zebranie zapytania do API, parsowania JSON i walidacji w `analyze_bug_report(text)` sprawia, że wywołujący dostaje od razu sprawdzony obiekt `BugAnalysis` albo konkretny błąd. Reszta kodu nie musi się wtedy martwić promptem, formatem JSON ani obsługą klienta API.
