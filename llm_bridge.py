from flask import Flask, request, jsonify
import os
import sys
from openai import OpenAI
import traceback
from datetime import datetime

# Disable output buffering for Docker logs
sys.stdout = sys.stdout
sys.stderr = sys.stderr

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HUGGINGFACE_API_KEY", "your-api-key-here"),
)

app = Flask(__name__)

@app.route("/rhasspy", methods=["POST"])
def rhasspy():
    try:
        data = request.get_json(force=True)
        text = data.get("text", "")
        intent_data = data.get("intent")

        print("=" * 50)
        print("Received from Rhasspy:", data)
        print("=" * 50)

        # Handle specific intents
        if intent_data and intent_data.get("name"):
            intent_name = intent_data.get("name")
            slots = data.get("slots", {})
            
            # GetTime intent
            if intent_name == "GetTime":
                current_time = datetime.now().strftime("%I:%M %p")
                response = {"speech": {"text": f"The current time is {current_time}"}}
                print(f"Responding with: {response}")
                return jsonify(response)
            
            # CatchAll, AskAnything or GeneralQuestion - extract the question from slots or use full text
            if intent_name in ["Question", "CatchAll", "AskAnything", "GeneralQuestion", "GetWeather"]:
                question_text = text
                if "question" in slots:
                    question_text = slots["question"].get("value", text)
                
                print(f"Sending to LLM: {question_text}")
                completion = client.chat.completions.create(
                    model="moonshotai/Kimi-K2-Instruct-0905",
                    messages=[
                        {
                            "role": "user",
                            "content": question_text
                        }
                    ],
                )
                
                print(f"HuggingFace Full Response: {completion}")
                answer = completion.choices[0].message.content
                print(f"Extracted Answer: {answer}")
                response = {"speech": {"text": answer}}
                print(f"Responding with: {response}")
                return jsonify(response)
            
            # For other intents, use LLM with context
            print(f"Sending to LLM with intent context: {intent_name}")
            completion = client.chat.completions.create(
                model="moonshotai/Kimi-K2-Instruct-0905",
                messages=[
                    {
                        "role": "system",
                        "content": f"The user intent is: {intent_name}. Respond appropriately to their request."
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],
            )
            
            print(f"HuggingFace Full Response: {completion}")
            answer = completion.choices[0].message.content
            print(f"Extracted Answer: {answer}")
            response = {"speech": {"text": answer}}
            print(f"Responding with: {response}")
            return jsonify(response)

        # NO intent → fallback to LLM
        print(f"No intent recognized, sending to LLM: {text}")
        completion = client.chat.completions.create(
            model="moonshotai/Kimi-K2-Instruct-0905",
            messages=[
                {
                    "role": "user",
                    "content": text
                }
            ],
        )
        
        print(f"HuggingFace Full Response: {completion}")
        answer = completion.choices[0].message.content
        print(f"Extracted Answer: {answer}")
        response = {"speech": {"text": answer}}
        print(f"Responding with: {response}")
        return jsonify(response)

    except Exception:
        traceback.print_exc()
        return jsonify({"speech": {"text": "Sorry, an internal error occurred."}})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
