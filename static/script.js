async function searchMovies() {
    const input = document.getElementById('movieInput');
    const resultsDiv = document.getElementById('results');
    const loadingDiv = document.getElementById('loading');
    const errorDiv = document.getElementById('error');
    
    const title = input.value;
    if (!title) return;

    // Resetowanie widoku
    resultsDiv.innerHTML = '';
    errorDiv.classList.add('hidden');
    loadingDiv.classList.remove('hidden');

    try {
        // Wysyłanie zapytania do serwera
        const response = await fetch('/api/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ title: title })
        });

        const data = await response.json();
        loadingDiv.classList.add('hidden');

        // Obługa błędów
        if (!response.ok) {
            errorDiv.textContent = data.error || 'Error occurred.';
            errorDiv.classList.remove('hidden');
            return;
        }

        // Wyświetlanie wyników
        data.forEach(movie => {
            const card = document.createElement('div');
            card.className = 'movie-card';
            
            // Budowanie adresu plakatu
            const imgUrl = movie.poster_path 
                ? `https://image.tmdb.org/t/p/w500${movie.poster_path}` 
                : 'https://via.placeholder.com/200x300?text=Brak+Okładki';

            // Formatowanie wyniku procentowego
            const percent = Math.round(movie.similarity * 100);

            card.innerHTML = `
                <img src="${imgUrl}" alt="${movie.title}">
                <div class="card-content">
                    <h3>${movie.title}</h3>
                    <div class="meta">${movie.release_date.split('-')[0]} | ${movie.genres}</div>
                    <div class="similarity-score">Similarity: ${percent}%</div>
                    <p class="desc">${movie.overview}</p>
                </div>
            `;
            resultsDiv.appendChild(card);
        });

    } catch (err) {
        console.error(err);
        loadingDiv.classList.add('hidden');
        errorDiv.textContent = 'Server connection error.';
        errorDiv.classList.remove('hidden');
    }
}

// Szukanie po naciśnięciu Enter
document.getElementById('movieInput').addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        searchMovies();
    }
});