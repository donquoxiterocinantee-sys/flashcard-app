#!/usr/bin/env python3
"""Flashcard App — Spaced repetition with SM-2 algorithm."""

import argparse
import json
import os
import random
from datetime import datetime, timedelta

DATA_FILE = "flashcards_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return {"decks": {}}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def sm2_schedule(card, quality):
    """SM-2 algorithm: quality 0-5 (0=complete fail, 5=perfect)."""
    if quality < 3:
        card["repetitions"] = 0
        card["interval"] = 1
    else:
        if card["repetitions"] == 0:
            card["interval"] = 1
        elif card["repetitions"] == 1:
            card["interval"] = 6
        else:
            card["interval"] = int(card["interval"] * card["ease_factor"])
        card["repetitions"] += 1
    
    card["ease_factor"] = max(1.3, card["ease_factor"] + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)))
    card["next_review"] = (datetime.now() + timedelta(days=card["interval"])).strftime("%Y-%m-%d")
    card["last_review"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    return card

def create_deck(args):
    data = load_data()
    if args.name in data["decks"]:
        print(f"Deck '{args.name}' already exists")
        return
    data["decks"][args.name] = {"cards": [], "created": datetime.now().isoformat()}
    save_data(data)
    print(f"Created deck: {args.name}")

def add_card(args):
    data = load_data()
    deck = data["decks"].get(args.deck)
    if not deck:
        print(f"Deck '{args.deck}' not found")
        return
    card = {
        "front": args.front, "back": args.back,
        "ease_factor": 2.5, "interval": 0, "repetitions": 0,
        "next_review": datetime.now().strftime("%Y-%m-%d"),
        "last_review": None, "created": datetime.now().isoformat()
    }
    deck["cards"].append(card)
    save_data(data)
    print(f"Added card: {args.front} → {args.back}")

def review_session(args):
    data = load_data()
    deck = data["decks"].get(args.deck)
    if not deck:
        print(f"Deck '{args.deck}' not found"); return
    
    today = datetime.now().strftime("%Y-%m-%d")
    due = [c for c in deck["cards"] if c["next_review"] <= today]
    
    if not due:
        print(f"No cards due for review in '{args.deck}'!")
        return
    
    random.shuffle(due)
    print(f"\nReview: {args.deck} ({len(due)} cards due)")
    print("Rate: 0=Again 1=Hard 2=Good 3=Easy")
    print("=" * 40)
    
    for i, card in enumerate(due):
        print(f"\nCard {i+1}/{len(due)}")
        print(f"  Q: {card['front']}")
        input("  Press Enter to reveal...")
        print(f"  A: {card['back']}")
        
        while True:
            try:
                quality = int(input("  Rating (0-3): "))
                if 0 <= quality <= 3: break
            except ValueError: pass
            print("  Enter 0, 1, 2, or 3")
        
        quality_map = {0: 0, 1: 2, 2: 3, 3: 5}
        card = sm2_schedule(card, quality_map[quality])
    
    save_data(data)
    print(f"\nSession complete! Reviewed {len(due)} cards.")

def show_stats(args):
    data = load_data()
    deck = data["decks"].get(args.deck)
    if not deck:
        print(f"Deck '{args.deck}' not found"); return
    
    today = datetime.now().strftime("%Y-%m-%d")
    cards = deck["cards"]
    due = [c for c in cards if c["next_review"] <= today]
    mastered = [c for c in cards if c["interval"] >= 21]
    
    print(f"\n{'='*40}")
    print(f" Stats: {args.deck}")
    print(f"{'='*40}")
    print(f"  Total cards: {len(cards)}")
    print(f"  Due today: {len(due)}")
    print(f"  Mastered (21+ days): {len(mastered)}")
    print(f"  New (never reviewed): {len([c for c in cards if c['last_review'] is None])}")

def main():
    parser = argparse.ArgumentParser(description="Flashcard App")
    sub = parser.add_subparsers(dest="command")
    
    deck_p = sub.add_parser("deck", help="Manage decks")
    deck_p.add_argument("action", choices=["create", "list"])
    deck_p.add_argument("--name")
    
    add_p = sub.add_parser("add", help="Add card")
    add_p.add_argument("--deck", required=True)
    add_p.add_argument("--front", required=True)
    add_p.add_argument("--back", required=True)
    
    rev_p = sub.add_parser("review", help="Review cards")
    rev_p.add_argument("--deck", required=True)
    
    stats_p = sub.add_parser("stats", help="View stats")
    stats_p.add_argument("--deck", required=True)
    
    args = parser.parse_args()
    if args.command == "deck":
        if args.action == "create": create_deck(args)
        elif args.action == "list":
            data = load_data()
            for name, deck in data["decks"].items():
                print(f"  {name}: {len(deck['cards'])} cards")
    elif args.command == "add": add_card(args)
    elif args.command == "review": review_session(args)
    elif args.command == "stats": show_stats(args)
    else: parser.print_help()

if __name__ == "__main__":
    main()
