import re
import csv
import os
from flask import Flask, render_template, request, jsonify
from groq import Groq
import json

from env import GROQ_API_KEY

CSV_FILENAME = "outputs.csv"
CSV_HEADERS = ["Transcript", "Summary", "Sentiment"]


def analyze_with_groq(transcript):
    # Initialize Groq client
    client = Groq(api_key=GROQ_API_KEY)
    text = transcript

    # Send request to Groq
    chat_completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an AI assistant that analyzes customer call transcripts. "
                    "For the given text, return a structured JSON with two fields:\n"
                    "1. summary - a concise summary of the customer's issue.\n"
                    "2. sentiment - something like “Frustrated/Negative”"
                )
            },
            {
                "role": "user",
                "content": text,
            },
        ],
        temperature=0.3, 
    )

    response = str(chat_completion.choices[0].message.content)
    response = re.sub(r"```(?:\w+)?\n", "", response)   
    response = response.replace("```", "")             
    return response


def save_to_csv(transcript: str, summary: str, sentiment: str, filename: str = CSV_FILENAME):
    """
    Append a row to the CSV file. Create file with header if it doesn't exist.
    Uses newline='' and utf-8 encoding for portability.
    """
    try:
        file_exists = os.path.isfile(filename)
        with open(filename, mode="a", newline='', encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile, quoting=csv.QUOTE_MINIMAL)
            if not file_exists:
                writer.writerow(CSV_HEADERS)
            writer.writerow([transcript, summary, sentiment])
    except Exception as e:
        try:
            app.logger.error(f"Failed to write to CSV ({filename}): {e}")
        except Exception:
            print(f"Failed to write to CSV ({filename}): {e}")


# Initialize the app
app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze_text():
    data = request.get_json()
    sentence = data.get('sentence', '')

    # Analyze the sentence using Groq
    analysis = analyze_with_groq(sentence)

    match = re.search(r'\{[\s\S]*\}', analysis)
    if match:
        try:
            parsed = json.loads(match.group(0))
            summary = parsed.get("summary", "").strip()
            sentiment = parsed.get("sentiment", "").strip()
            # Save to CSV only when we successfully parsed JSON from the model response
            save_to_csv(sentence, summary, sentiment)
        except json.JSONDecodeError:
            summary, sentiment = "", "neutral"
        except Exception as e:
            # Any unexpected error during saving/parsing should be logged but shouldn't crash the endpoint
            app.logger.error(f"Unexpected error while parsing/saving analysis: {e}")
            summary, sentiment = "", "neutral"
    else:
        summary, sentiment = "", "neutral"

    return jsonify({
        'summary': summary,
        'sentiment': sentiment
    })


# Run the app
if __name__ == "__main__":
    app.run(debug=True)
