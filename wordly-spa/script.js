const input = document.getElementById('word-input');
const searchBtn = document.getElementById('search-btn');
const resultDiv = document.getElementById('result');
const errorDiv = document.getElementById('error');

// Allow pressing Enter key to search
input.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        searchWord();
    }
});

searchBtn.addEventListener('click', searchWord);

function searchWord() {
    const word = input.value.trim().toLowerCase();
    
    if (word === '') {
        showError('Please enter a word!');
        return;
    }

    // Clear previous results
    resultDiv.innerHTML = '';
    resultDiv.classList.add('result-hidden');
    errorDiv.classList.add('error-hidden');

    // Fetch from Free Dictionary API
    fetch(`https://api.dictionaryapi.dev/api/v2/entries/en/${word}`)
        .then(response => {
            if (!response.ok) {
                throw new Error('Word not found');
            }
            return response.json();
        })
        .then(data => {
            displayResult(data[0]);  // data is an array, we want the first object
        })
        .catch(err => {
            showError('Word not found or network error. Try again!');
            console.error(err);
        });
}

function displayResult(entry) {
    resultDiv.classList.remove('result-hidden');

    // Word and phonetic
    const wordTitle = document.createElement('h2');
    wordTitle.className = 'word-title';
    wordTitle.textContent = entry.word;

    const phonetic = document.createElement('p');
    phonetic.className = 'phonetic';
    
    // Find phonetic text
    let phoneticText = entry.phonetic || '';
    if (entry.phonetics) {
        const withText = entry.phonetics.find(p => p.text);
        if (withText) phoneticText = withText.text;
    }
    phonetic.textContent = phoneticText;

    // Audio button (if available)
    let audioBtn = '';
    if (entry.phonetics) {
        const withAudio = entry.phonetics.find(p => p.audio);
        if (withAudio && withAudio.audio) {
            const audioUrl = withAudio.audio.startsWith('http') ? withAudio.audio : 'https:' + withAudio.audio;
            audioBtn = `<button class="audio-btn" onclick="new Audio('${audioUrl}').play()">🔊 Play Pronunciation</button>`;
        }
    }

    let html = `
        <div>
            ${wordTitle.outerHTML}
            ${phonetic.outerHTML}
            ${audioBtn}
        </div>
    `;

    // Meanings
    entry.meanings.forEach(meaning => {
        const meaningDiv = document.createElement('div');
        meaningDiv.className = 'meaning';

        const pos = document.createElement('div');
        pos.className = 'part-of-speech';
        pos.textContent = meaning.partOfSpeech;

        meaningDiv.appendChild(pos);

        meaning.definitions.forEach((def, index) => {
            const defP = document.createElement('p');
            defP.className = 'definition';
            defP.innerHTML = `<strong>${index + 1}.</strong> ${def.definition}`;

            if (def.example) {
                const ex = document.createElement('p');
                ex.className = 'example';
                ex.textContent = `"${def.example}"`;
                defP.appendChild(ex);
            }

            meaningDiv.appendChild(defP);

            // Synonyms
            if (def.synonyms && def.synonyms.length > 0) {
                const syn = document.createElement('div');
                syn.className = 'synonyms';
                syn.innerHTML = `<strong>Synonyms:</strong> ${def.synonyms.join(', ')}`;
                meaningDiv.appendChild(syn);
            }
        });

        html += meaningDiv.outerHTML;
    });

    resultDiv.innerHTML = html;
}

function showError(message) {
    errorDiv.textContent = message;
    errorDiv.classList.remove('error-hidden');
}