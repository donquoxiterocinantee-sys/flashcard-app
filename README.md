# Flashcard App

Spaced repetition flashcard system using the SM-2 algorithm for optimal learning.

## Features
- Create decks and cards
- Spaced repetition scheduling (SM-2 algorithm)
- Review sessions with adaptive difficulty
- Progress tracking per deck
- CSV import/export
- Statistics and streaks

## Installation
```bash
pip install -r requirements.txt
```

## Usage
```bash
# Create a deck
python flashcards.py deck create --name "Spanish Vocab"

# Add cards
python flashcards.py add --deck "Spanish Vocab" --front "Hola" --back "Hello"
python flashcards.py add --deck "Spanish Vocab" --front "Gracias" --back "Thank you"

# Start review
python flashcards.py review --deck "Spanish Vocab"

# View stats
python flashcards.py stats --deck "Spanish Vocab"

# Import from CSV
python flashcards.py import --deck "Spanish Vocab" --file cards.csv
```

## SM-2 Algorithm
Cards are scheduled based on how well you remember them:
- Easy → review in 4+ days
- Good → review in 1 day
- Hard → review in 10 minutes
- Again → review immediately
