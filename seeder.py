import sqlite3
import requests
import pickle
from sentence_transformers import SentenceTransformer
import numpy as np
import time

TMDB_API_KEY = ''
DB_NAME = 'movies.db'
MODEL_NAME = 'all-MiniLM-L6-v2'
PAGE_TO_FETCH = 350

# Wagi
WEIGHTS = {
    'overview': 0.45,
    'genres': 0.25,
    'actors': 0.1,
    'director': 0.2
}

print(f"Model loading {MODEL_NAME}...")
model = SentenceTransformer(MODEL_NAME)

def prepare_database():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tmdb_id INTEGER UNIQUE,
            title TEXT,
            overview TEXT,
            genres TEXT,
            director TEXT,
            actors TEXT, 
            poster_path TEXT,
            release_date TEXT,
            plot_embedding BLOB,
            vote_average REAL,
            vote_count INTEGER
        )
    ''')
    conn.commit()
    conn.close()

def get_genres_map():
    """Pobiera mapę gatunków {id: nazwa}"""
    url = f"https://api.themoviedb.org/3/genre/movie/list?api_key={TMDB_API_KEY}&language=en-US"
    try:
        response = requests.get(url).json()
        return {g['id']: g['name'] for g in response.get('genres', [])}
    except:
        return {}

def get_credits(movie_id):
    """Pobiera reżysera i top 10 aktorów"""
    url = f"https://api.themoviedb.org/3/movie/{movie_id}/credits?api_key={TMDB_API_KEY}&language=en-US"
    director = "Unknown"
    actors_list = []
    
    try:
        response = requests.get(url)
        data = response.json()
        
        # 1. Szukamy reżysera
        for crew_member in data.get('crew', []):
            if crew_member.get('job') == 'Director':
                director = crew_member.get('name')
                break
        
        # 2. Szukamy aktorów
        for actor in data.get('cast', [])[:10]:
            actors_list.append(actor.get('name'))
            
    except Exception as e:
        print(f"Błąd pobierania obsady dla ID {movie_id}: {e}")
        pass

    return director, ", ".join(actors_list)

def fetch_and_save_movies():
    genres_map = get_genres_map()
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    counter = 0
    
    for page in range(1, PAGE_TO_FETCH + 1):
        print(f"PAGE: {page}")
        url = f"https://api.themoviedb.org/3/movie/popular?api_key={TMDB_API_KEY}&language=en-US&page={page}"
        
        try:
            data = requests.get(url).json()
        except Exception as e:
            print(f"Page fetch error: {page}: {e}")
            continue
        
        for movie in data.get('results', []):
            try:
                if not movie.get('overview'):
                    continue

                # 1. Pobieramy szczegóły
                director, actors_str = get_credits(movie['id'])
                
                # 2. Gatunki
                movie_genres = [genres_map.get(gid, '') for gid in movie.get('genre_ids', [])]
                genres_str = ", ".join(filter(None, movie_genres))

                # 3. Wektoryzacja z wagami
                # Tworzymy wektory składowe
                val_overview = f"{movie['title']}. {movie['overview']}"
                val_genres = genres_str if genres_str else "Unknown"
                val_actors = actors_str if actors_str else "Unknown"
                val_director = director if director else "Unknown"

                emb_overview = model.encode(val_overview)
                emb_genres = model.encode(val_genres)
                emb_actors = model.encode(val_actors)
                emb_director = model.encode(val_director)

                # Obliczamy średnią ważoną
                weighted_vector = (
                    (emb_overview * WEIGHTS['overview']) +
                    (emb_genres * WEIGHTS['genres']) +
                    (emb_actors * WEIGHTS['actors']) +
                    (emb_director * WEIGHTS['director'])
                )

                # Normalizacja wektora (ważne dla Cosine Similarity)
                norm = np.linalg.norm(weighted_vector)
                if norm > 0:
                    weighted_vector = weighted_vector / norm

                embedding_blob = pickle.dumps(weighted_vector)
                
                # 4. Zapis do bazy
                c.execute('''
                    INSERT OR IGNORE INTO movies 
                    (tmdb_id, title, overview, genres, director, actors, poster_path, release_date, plot_embedding, vote_average, vote_count)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    movie['id'],
                    movie['title'],
                    movie['overview'],
                    genres_str,
                    director,
                    actors_str,
                    movie.get('poster_path', ''),
                    movie.get('release_date', ''),
                    embedding_blob,
                    movie.get('vote_average', 0),
                    movie.get('vote_count', 0)
                ))
                
                print(f"Saved: {movie['title']}")
                counter += 1
                
            except Exception as e:
                print(f"Error with the movie: {movie.get('title', 'Unknown')}: {e}")

    conn.commit()
    conn.close()
    print(f"\nSaved {counter} movies.")

if __name__ == "__main__":
    prepare_database()
    fetch_and_save_movies()