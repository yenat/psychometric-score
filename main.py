from flask import Flask, request, jsonify
import random
import os
from datetime import datetime
from typing import Dict, Any, List
import requests
import copy
import json
import time

app = Flask(__name__)

# --- PSYCHOMETRIC QUESTION & SCORING DATA ---
questions_bank = {
    "financial_discipline": [
        {"id": "F1", "text": "How do you primarily manage your income and expenses?",
         "options": [
            {"text": "I write down a plan for my spending each week/month.", "score": 5},
            {"text": "I keep a mental note of my money.", "score": 3},
            {"text": "I just spend as I need to, without a plan.", "score": 1}
         ]},
        {"id": "F2", "text": "If an unexpected family illness required 5,000 ETB, where would the money most likely come from?",
         "options": [
            {"text": "My personal emergency savings.", "score": 5},
            {"text": "A loan from a family member or friend.", "score": 3},
            {"text": "Selling a valuable item I own.", "score": 2},
            {"text": "An 'Equb' or community fund.", "score": 4}
         ]},
        {"id": "F3", "text": "How often do you use mobile money services (e.g., CBE Birr, Telebirr)?",
         "options": [
            {"text": "Daily for small purchases and transactions.", "score": 5},
            {"text": "Weekly for larger transfers or bill payments.", "score": 4},
            {"text": "Only a few times a month for specific needs.", "score": 3},
            {"text": "Rarely or never.", "score": 1}
         ]},
        {"id": "F4", "text": "Which statement best describes your savings habits?",
         "options": [
            {"text": "I save a fixed percentage of my income every pay period.", "score": 5},
            {"text": "I save whatever is left over at the end of the month.", "score": 3},
            {"text": "I don't save any money.", "score": 1}
         ]},
        {"id": "F5", "text": "When you receive a bonus or extra income, what is your first thought?",
         "options": [
            {"text": "I'll use it to increase my savings or investments.", "score": 5},
            {"text": "I can buy something I've wanted for a long time.", "score": 3},
            {"text": "I need to pay off some existing debts.", "score": 4},
            {"text": "This will make day-to-day spending easier for a while.", "score": 2}
         ]},
        {"id": "F6", "text": "What best describes your approach to budget tracking?",
         "options": [
            {"text": "I use a detailed spreadsheet or an app to track every expense.", "score": 5},
            {"text": "I have a general idea of my spending but don't track every detail.", "score": 3},
            {"text": "I don't track my spending at all.", "score": 1}
         ]},
        {"id": "F7", "text": "How do you handle unexpected expenses?",
         "options": [
            {"text": "I have a dedicated emergency fund to cover them.", "score": 5},
            {"text": "I rely on a credit card or a short-term loan.", "score": 2},
            {"text": "I have to sell an asset or borrow from family.", "score": 1}
         ]},
        {"id": "F8", "text": "What is your main goal for saving money?",
         "options": [
            {"text": "To build long-term wealth and financial security.", "score": 5},
            {"text": "To save for a specific short-term purchase like a phone.", "score": 3},
            {"text": "I don't save money, I prefer to spend it.", "score": 1}
         ]}
    ],
    "risk_tolerance": [
        {"id": "R1", "text": "You have 5,000 ETB to invest. Which of these options would you choose?",
         "options": [
            {"text": "Deposit it in a savings account to earn a small, guaranteed return.", "score": 1},
            {"text": "Invest it in a stable, established business with modest returns.", "score": 3},
            {"text": "Lend it to a new, promising business for a potentially high return.", "score": 5}
         ]},
        {"id": "R2", "text": "Imagine you lost your job and had no income for the next three months. What is your most likely first step?",
         "options": [
            {"text": "Immediately reduce all non-essential spending to the bare minimum.", "score": 4},
            {"text": "Seek help from family or community networks like 'Idir'.", "score": 2},
            {"text": "Look for any type of work, even temporary or low-paying.", "score": 3},
            {"text": "Use my savings or sell an asset to get by.", "score": 5}
         ]},
        {"id": "R3", "text": "I feel comfortable making an investment that could lose a significant amount of money in the hope of making a lot more.",
         "options": [
            {"text": "Strongly agree", "score": 5},
            {"text": "Agree", "score": 4},
            {"text": "Disagree", "score": 2},
            {"text": "Strongly disagree", "score": 1}
         ]},
        {"id": "R4", "text": "When presented with a financial opportunity that has a 50% chance of a high return and a 50% chance of losing your initial investment, you would...",
         "options": [
            {"text": "Definitely take the risk.", "score": 5},
            {"text": "Consider it, but probably pass.", "score": 3},
            {"text": "Pass on it, as the risk is too high.", "score": 1}
         ]},
        {"id": "R5", "text": "How do you view a business venture that fails?",
         "options": [
            {"text": "It's a valuable learning experience.", "score": 5},
            {"text": "It's a sign of bad luck and should be avoided.", "score": 2},
            {"text": "It's a failure of judgment and a waste of resources.", "score": 1}
         ]},
        {"id": "R6", "text": "Which of the following describes your investment strategy?",
         "options": [
            {"text": "I prefer to stick to low-risk investments with guaranteed returns.", "score": 1},
            {"text": "I balance my investments between safe and high-growth options.", "score": 3},
            {"text": "I am willing to take on significant risk for high potential returns.", "score": 5}
         ]},
        {"id": "R7", "text": "You have an opportunity to join a new 'Equb' (community savings group). This group has higher contributions but also a faster payout cycle. How do you feel?",
         "options": [
            {"text": "Excited about the potential for quicker access to a lump sum.", "score": 5},
            {"text": "Cautious, I would prefer a more established 'Equb' with lower contributions.", "score": 2},
            {"text": "Indifferent, I am not interested in 'Equb' at all.", "score": 1}
         ]}
    ],
    "social_responsibility": [
        {"id": "S1", "text": "How would you describe your level of involvement in 'Idir' or 'Equb'?",
         "options": [
            {"text": "I am a key organizer and active participant.", "score": 5},
            {"text": "I am a regular member and contribute when needed.", "score": 3},
            {"text": "I am a passive member who just contributes money.", "score": 2},
            {"text": "I am not a member of either.", "score": 1}
         ]},
        {"id": "S2", "text": "If a close family member needed financial help, what would be your typical response?",
         "options": [
            {"text": "I would give them what they need without expecting it back.", "score": 5},
            {"text": "I would lend them the money and expect them to repay me.", "score": 4},
            {"text": "I would help them find other sources of financial help.", "score": 3},
            {"text": "I would only help if I had extra money to spare.", "score": 1}
         ]},
        {"id": "S3", "text": "When you borrow money from a community member, what is your biggest motivation to repay it on time?",
         "options": [
            {"text": "My personal reputation and pride.", "score": 5},
            {"text": "The fear of social exclusion or gossip.", "score": 3},
            {"text": "The legal obligation to repay the debt.", "score": 2},
            {"text": "To maintain a good relationship with the person who lent me the money.", "score": 4}
         ]},
        {"id": "S4", "text": "A friend starts a new business. How do you support them?",
         "options": [
            {"text": "I would be one of their first customers and refer others.", "score": 5},
            {"text": "I would wish them well and check on their progress.", "score": 3},
            {"text": "I would advise them on the risks and challenges.", "score": 2}
         ]}
    ],
    "cognitive_biases": [
        {"id": "C1", "text": "Which of these two options would you prefer?",
         "options": [
            {"text": "Receive 600 ETB in one month.", "score": 5},
            {"text": "Receive 500 ETB today.", "score": 1}
         ]},
        {"id": "C2", "text": "On a scale of 1-5, how would you rate your financial knowledge compared to others?",
         "options": [
            {"text": "Much less knowledgeable", "score": 1},
            {"text": "Less knowledgeable", "score": 2},
            {"text": "About the same", "score": 3},
            {"text": "More knowledgeable", "score": 4},
            {"text": "Much more knowledgeable", "score": 5}
         ]},
        {"id": "C3", "text": "Have you ever lost money on an investment or business decision?",
         "options": [
            {"text": "Yes, and I learned from the mistake.", "score": 5},
            {"text": "Yes, but it was due to bad luck, not my poor judgment.", "score": 1},
            {"text": "No, I have always been successful with my financial decisions.", "score": 3}
         ]},
        {"id": "C4", "text": "You are considering a loan. You are told that 90% of people who took this loan have no issues repaying it. How does this make you feel?",
         "options": [
            {"text": "Very confident; I am likely to be in the 90%.", "score": 1},
            {"text": "Somewhat confident, but I will still do my own research.", "score": 5},
            {"text": "Wary; I'm concerned about being in the 10% that struggles.", "score": 3}
         ]}
    ]
}

def get_randomized_questions() -> List[Dict[str, Any]]:
    """
    Selects a random subset of questions from the bank, shuffles their order,
    and shuffles the options for each question. This creates a dynamic,
    non-repeatable test every time.
    """
    questions_for_test = []
    
    # Get a list of category names and shuffle it
    category_names = list(questions_bank.keys())
    random.shuffle(category_names)

    # For each category, select a random subset of 3 questions
    for category_name in category_names:
        # Create a deep copy to ensure the original data isn't modified
        category_questions = copy.deepcopy(questions_bank[category_name])
        random.shuffle(category_questions)
        
        # Select the first 3 questions from the shuffled list
        selected_questions = category_questions[:3]

        # Shuffle the options for each selected question
        for question in selected_questions:
            random.shuffle(question['options'])
        
        questions_for_test.append({"category": category_name, "questions": selected_questions})

    return questions_for_test


def calculate_psychometric_score(answers: Dict[str, int], question_data: List[Dict[str, Any]]) -> int:
    """Calculates the final psychometric score based on user answers and the dynamic question data."""
    raw_score = 0
    max_raw_score = 0
    min_raw_score = 0
    
    # Calculate scores and ranges based on the specific questions that were asked
    for category in question_data:
        for q in category['questions']:
            if q['id'] in answers:
                raw_score += answers[q['id']]
            max_raw_score += max(opt['score'] for opt in q['options'])
            min_raw_score += min(opt['score'] for opt in q['options'])

    max_target_score = 850
    min_target_score = 300

    if max_raw_score == min_raw_score: # Prevents division by zero
        return min_target_score
    if raw_score <= min_raw_score:
        return min_target_score
    if raw_score >= max_raw_score:
        return max_target_score

    # Apply the scaling formula
    scaled_score = (
        (raw_score - min_raw_score) / (max_raw_score - min_raw_score)
    ) * (max_target_score - min_target_score) + min_target_score
    
    return int(round(scaled_score))


def get_trust_level(score: int) -> str:
    """Determine the trust level based on the psychometric score."""
    if score >= 750:
        return "HIGH"
    elif 500 <= score < 750:
        return "MODERATE"
    else:
        return "LOW"

@app.route("/questions", methods=["GET"])
def get_questions():
    """Endpoint to get a randomized subset of questions from the hardcoded bank."""
    questions_list = get_randomized_questions()
    return jsonify({"questions": questions_list}), 200

@app.route("/psychometric-score", methods=["POST"])
def psychometric_score():
    """Endpoint for calculating a psychometric score using dynamic questions."""
    try:
        request_data = request.get_json()
        if not request_data:
            return jsonify({'error': 'No JSON data provided'}), 400

        fayda_number = request_data.get('fayda_number')
        callback_url = request_data.get('callbackUrl')
        answers = request_data.get('answers', {})
        questions = request_data.get('questions') # Get the questions that were presented to the user

        if not fayda_number or not questions:
            return jsonify({'error': 'fayda_number and questions are required'}), 400
        
        # Calculate the score based on the questions provided in the request
        score = calculate_psychometric_score(answers, questions)
        trust_level = get_trust_level(score)

        # Build the response
        response_data = {
            "fayda_number": fayda_number,
            "type": "PSYCHOMETRIC_SCORE",
            "score": score,
            "trust_level": trust_level,
            "timestamp": datetime.now().isoformat()
        }

        # Send to callback URL if provided
        if callback_url:
            try:
                requests.post(
                    callback_url,
                    json=response_data,
                    timeout=10
                )
                print(f"Successfully sent result to callback URL: {callback_url}")
            except Exception as e:
                print(f"Failed to send callback: {str(e)}")

        return jsonify(response_data)

    except Exception as e:
        error_response = {'error': str(e)}
        if 'fayda_number' in locals() and callback_url:
             try:
                requests.post(
                    callback_url,
                    json={**error_response, 'fayda_number': fayda_number},
                    timeout=10
                )
             except Exception:
                pass
        return jsonify(error_response), 500

@app.route("/")
def home():
    return jsonify({"message": "Psychometric Scoring API"}), 200

@app.route("/health")
def health_check():
    return jsonify({"status": "healthy"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=6060)
