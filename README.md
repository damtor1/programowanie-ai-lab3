# Zajęcia 3 - model w aplikacji

## 1. Przygotowanie środowiska

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Klucz API

Skopiuj `.env.example` jako `.env`:

```bash
cp .env.example .env
```

Następnie wpisz własny klucz:

```text
GROQ_API_KEY=...
```

Plik `.env` jest w `.gitignore` i nie powinien trafić do repozytorium.

## 3. Uruchomienie

```bash
python app.py
```

## Oddanie

Oddaj repozytorium z kodem i uzupełnionym `answers.md`, ale bez `.env`.

## Model używany na zajęciach

```python
MODEL = "qwen/qwen3.8-27b"
```

## Klient API

Na zajęciach korzystamy z biblioteki `openai`, ale requesty wysyłamy do GroqCloud:

```python
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)
```

`OpenAI` jest tutaj klientem zgodnego API. Nie oznacza to, że korzystamy z modeli OpenAI.
GroqCloud udostępnia endpoint zgodny z OpenAI API.

Później ten sam wzorzec można wykorzystać z serwerem vLLM, np.:

```python
client = OpenAI(
    api_key="token-local",
    base_url="http://localhost:8000/v1",
)
```

Wtedy zmieniają się przede wszystkim `base_url`, klucz i nazwa modelu.
Nie wszystkie dodatkowe parametry muszą być identycznie obsługiwane przez każdy backend.

## Parametry używane na zajęciach

W requestach używamy:

```python
reasoning_effort="none"
max_completion_tokens=200
```

Dla prostych klasyfikacji można ustawić `max_completion_tokens=100`.

## JSON Object Mode

```python
response_format={"type": "json_object"}
```

Ten tryb pomaga uzyskać poprawny składniowo JSON. Poprawność pól i wartości nadal sprawdzamy w aplikacji przez Pydantic.
