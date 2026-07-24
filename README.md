# Movie Recommendation App

Aplikacja webowa rekomendująca filmy na podstawie **semantycznego podobieństwa treści** (content-based filtering). Podobieństwo między filmami wyznaczane jest przy użyciu embeddingów generowanych przez model **Sentence-BERT** (`all-MiniLM-L6-v2`), łączących informacje o fabule, gatunku, obsadzie i reżyserii filmu w jeden wektor porównywany miarą podobieństwa kosinusowego.

Projekt zrealizowany jako praca licencjacka.

![Python](https://img.shields.io/badge/Python-3.19%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.1-black)
![License](https://img.shields.io/badge/License-Apache%202.0-green)

## Funkcjonalności

- **Wyszukiwanie filmów w czasie rzeczywistym** — podpowiedzi tytułów podczas wpisywania frazy
- **Rekomendacje oparte na treści** — dla każdego filmu generowana jest lista 10 najbardziej podobnych tytułów
- **Wyjaśnialność rekomendacji** — każda rekomendacja zawiera czytelne uzasadnienie (wspólny gatunek, reżyser, obsada, motywy fabularne), a nie tylko surowy wynik liczbowy
- **Strona główna** — losowo prezentowane, wysoko oceniane filmy jako punkt startowy dla nowego użytkownika
- **Szybkie odpowiedzi** — embeddingi generowane są jednorazowo (offline), dzięki czemu rekomendacje liczone są w czasie rzeczywistym bez opóźnień

## Zrzuty ekranu

## Stos technologiczny

| Warstwa | Technologia |
|---|---|
| Backend | Python, Flask |
| Wektoryzacja semantyczna | `sentence-transformers` (model `all-MiniLM-L6-v2`) |
| Obliczenia / podobieństwo | NumPy, scikit-learn (`cosine_similarity`) |
| Baza danych | SQLite |
| Źródło danych | [The Movie Database (TMDb) API](https://www.themoviedb.org/documentation/api) |

Pełna lista zależności: [`requirements.txt`](./requirements.txt).

## Architektura

System podzielony jest na dwie niezależne warstwy:

- **Warstwa offline** (`seeder.py`) — pobiera dane o filmach z TMDb, generuje embeddingi semantyczne (ważona suma wektorów fabuły, gatunku, obsady i reżysera) i zapisuje je w bazie SQLite.
- **Warstwa online** (`app.py`) — wczytuje przygotowane dane do pamięci przy starcie, obsługuje żądania HTTP i wylicza podobieństwo kosinusowe na żądanie użytkownika. Nie generuje żadnych nowych embeddingów — działa wyłącznie na tym, co przygotowała warstwa offline.

## Instalacja i uruchomienie

### Wymagania
- Python 3.19+
- klucz API do [The Movie Database](https://www.themoviedb.org/settings/api) (wymagany tylko do (re)generowania bazy danych przez `seeder.py`)

### Kroki

```bash
# 1. Sklonuj repozytorium
git clone <adres-twojego-repo>
cd <nazwa-repo>

# 2. Utwórz i aktywuj wirtualne środowisko
python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate         # Windows

# 3. Zainstaluj zależności
pip install -r requirements.txt
```

### Uruchomienie aplikacji

Jeśli plik `movies.db` już istnieje w katalogu projektu (jest dołączony do repozytorium), możesz od razu uruchomić aplikację:

```bash
python app.py
```

Aplikacja domyślnie wystartuje pod adresem `http://127.0.0.1:5000/`.


## Struktura projektu
```
.
├── static/                 # Statyczne zasoby frontendu
│   ├── logo.png
│   ├── script.js
│   └── style.css
├── templates/               # Szablony HTML (Jinja2)
│   ├── index.html            # Strona główna
│   └── movie.html             # Strona szczegółów filmu i rekomendacji
├── app.py                      # Aplikacja Flask (warstwa online) — routing, wyszukiwanie, rekomendacje
├── seeder.py                    # Skrypt zasilający bazę danych (warstwa offline) — pobieranie z TMDb i wektoryzacja
├── movies.db                     # Baza danych SQLite z metadanymi filmów i embeddingami
├── requirements.txt                # Zależności Python
└── README.md
```


## Autor
- **Imię i nazwisko:** Marcin Duda
