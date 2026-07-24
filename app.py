from flask import Flask, request, jsonify, render_template
import sqlite3
import pickle
from sklearn.metrics.pairwise import cosine_similarity
import random
import re

app = Flask(__name__)
DB_NAME = 'movies.db'

def load_data():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, tmdb_id, title, genres, poster_path, overview, director, actors, release_date, plot_embedding, vote_average, vote_count FROM movies WHERE poster_path IS NOT NULL")
    rows = c.fetchall()
    conn.close()

    movies = []
    for row in rows:
        movies.append({
            'id': row[0],
            'tmdb_id': row[1],
            'title': row[2],
            'genres': row[3],
            'poster_path': row[4],
            'overview': row[5],
            'director': row[6],
            'actors': row[7],
            'release_date': row[8],
            'vector': pickle.loads(row[9]),
            'vote_average': row[10] if row[10] is not None else 0,
            'vote_count': row[11] if row[11] is not None else 0
        })
    print(f"Loaded {len(movies)} movies.")
    return movies

ALL_MOVIES = load_data()

def get_explanation(target, recommended):
    reasons = []

    #1. Wspólne gatunki
    target_genres = set(g.strip() for g in target['genres'].split(','))
    recommended_genres = set(g.strip() for g in recommended['genres'].split(','))
    common_genres = target_genres & recommended_genres
    if common_genres:
        reasons.append(f'<b>Genres</b>: {", ".join(list(common_genres))}')

    #2. Porównanie reżyserów
    if target.get('director') and target['director'] == recommended.get('director'):
        reasons.append(f'<b>Both directed by</b>: {target["director"]}')

    #3. Porównanie aktorów
    target_actors = set(a.strip() for a in str(target.get('actors', '')).split(','))
    recommended_actors = set(a.strip() for a in str(recommended.get('actors', '')).split(','))
    common_actors = target_actors & recommended_actors
    if common_actors:
        reasons.append(f'<b>Cast</b>: {", ".join(list(common_actors)[:2])}')
    
    def clean_overview(text):
        words = re.findall(r'\w+', text.lower())
        return {w for w in words if len(w) > 3}
    

    stop_words = {'the', 'and', 'with', 'this', 'from', 'that', 'after', 'about', 'their', 'into', 'which', 'there', 'when', 'what', 'your', 'have', 'just', 'more', 'like', 'than', 'some', 'also', 'over', 'most', 'such'}
    common_plot = (clean_overview(target.get('overview', '')) & clean_overview(recommended.get('overview', ''))) - stop_words

    if common_plot:
        plot_keywords = sorted(list(common_plot), key=len, reverse=True)[:3]
        reasons.append(f'<b>Plot keywords</b>: {", ".join(plot_keywords)}')
    if not reasons:
        return "<b>Strong plot connection</b>."
    
    return "\n".join(reasons)

def get_recommendations(target_movie, limit=10):
    target_vector = target_movie['vector'].reshape(1, -1)
    
    all_vectors = [m['vector'] for m in ALL_MOVIES]
    
    similarities = cosine_similarity(target_vector, all_vectors)[0]
    
    top_indices = similarities.argsort()[-(limit+1):][::-1]
    
    final_results = []
    for idx in top_indices:
        movie = ALL_MOVIES[idx]
        
        if movie['id'] == target_movie['id']:
            continue
          
        explanation = get_explanation(target_movie, movie)
        
        final_results.append({
            'id': movie['id'],
            'title': movie['title'],
            'similarity': round(similarities[idx] * 100),
            'poster_path': movie['poster_path'],
            'release_date': movie['release_date'],
            'explanation': explanation
        })
        
        if len(final_results) >= limit:
            break
            
    return final_results

#ROUTING

@app.route('/')
def index():

    good_movies = [m for m in ALL_MOVIES if m['vote_average'] >= 7.0 and m['vote_count'] >= 300]

    random_movies = random.sample(good_movies, min(len(good_movies), 10))

    return render_template('index.html', movies=random_movies)

#Endpoint do podpowiedzi w wyszukiwarce (Live Search)
@app.route('/api/search')
def search_api():
    query = request.args.get('q', '').lower()
    if not query:
        return jsonify([])
    
    # Szukamy filmów, które zawierają wpisaną frazę
    results = [
        {'id': m['id'], 'title': m['title'], 'poster_path': m['poster_path']} 
        for m in ALL_MOVIES if query in m['title'].lower()
    ]
    return jsonify(results[:10]) # Zwracamy max 10 podpowiedzi

# Podstrona szczegółów filmu
@app.route('/movie/<int:movie_id>')
def movie_details(movie_id):
    movie = next((m for m in ALL_MOVIES if m['id'] == movie_id), None)
    
    if not movie:
        return "Film nie znaleziony", 404
        
    recommendations = get_recommendations(movie, limit=10)
    
    return render_template('movie.html', movie=movie, recs=recommendations)

if __name__ == '__main__':
    app.run(debug=True)