import requests
import json
from typing import Dict, Any, List

API_URL = "http://localhost:6060"

def get_questions() -> List[Dict[str, Any]]:
    """Fetches questions from the Flask API."""
    try:
        response = requests.get(f"{API_URL}/questions")
        response.raise_for_status() # Raise an exception for bad status codes
        return response.json()['questions']
    except requests.exceptions.RequestException as e:
        print(f"Error fetching questions: {e}")
        print("Please make sure your Flask API is running on port 6060.")
        return None

def submit_answers(fayda_number: str, answers: Dict[str, int], questions_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Submits answers and the original questions to the Flask API for scoring."""
    try:
        payload = {
            "fayda_number": fayda_number,
            "answers": answers,
            "questions": questions_data,
            "callbackUrl": "http://127.0.0.1:8000/callback" # Example callback URL
        }
        print("\n--- Assessment Complete! Calculating your score... ---")
        response = requests.post(f"{API_URL}/psychometric-score", json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error submitting answers: {e}")
        return None

def main():
    """Main function to run the psychometric test."""
    print("--- Welcome to the Psychometric Test Prototype! ---")
    fayda_number = input("Please enter your fayda number: ")

    questions_data = get_questions()
    if not questions_data:
        return

    print("\n--- Starting the Assessment ---")
    
    all_answers = {}
    
    for category in questions_data:
        category_name = category['category']
        category_questions = category['questions']
        
        print(f"\n[Category: {category_name}]")
        
        for q in category_questions:
            print(f"\n{q['text']}")
            # Process the options in their new, randomized order
            options_map = {}
            for i, option in enumerate(q['options']):
                option_number = i + 1
                options_map[option_number] = option['score']
                print(f"  {option_number}. {option['text']}")
            
            while True:
                try:
                    choice = int(input(f"Enter your choice (1-{len(q['options'])}): "))
                    if 1 <= choice <= len(q['options']):
                        # Use the randomized index to get the correct score
                        all_answers[q['id']] = options_map[choice]
                        break
                    else:
                        print("Invalid choice. Please enter a number within the specified range.")
                except ValueError:
                    print("Invalid input. Please enter a number.")
    
    if all_answers:
        response_data = submit_answers(fayda_number, all_answers, questions_data)
        if response_data:
            print("\n--- API Response ---")
            print(json.dumps(response_data, indent=2))
            print(f"\nFinal Score: {response_data.get('score')}")
            print(f"Trust Level: {response_data.get('trust_level')}")

if __name__ == "__main__":
    main()
