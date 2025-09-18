# app.py - Emotional Chatbot Backend
from flask import Flask, request, jsonify
from flask_cors import CORS
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import re
import random
from datetime import datetime
import json

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')

    for resource in ['punkt', 'punkt_tab', 'stopwords']:
        try:
            if resource in ['punkt', 'punkt_tab']:
                nltk.data.find(f'tokenizers/{resource}')
            else:
                nltk.data.find(f'corpora/{resource}')
        except LookupError:
            nltk.download(resource)


app = Flask(__name__)
CORS(app)

class EmotionDetector:
    def __init__(self):
        # Emotion keywords mapping
        self.emotion_patterns = {
            'happy': ['happy', 'joy', 'excited', 'wonderful', 'great', 'amazing', 'fantastic', 
                     'awesome', 'brilliant', 'excellent', 'perfect', 'love', 'celebrate'],
            'sad': ['sad', 'depressed', 'down', 'unhappy', 'miserable', 'terrible', 
                   'awful', 'horrible', 'upset', 'crying', 'tears', 'lonely'],
            'angry': ['angry', 'mad', 'furious', 'irritated', 'annoyed', 'frustrated', 
                     'rage', 'hate', 'disgusted', 'outraged'],
            'stressed': ['stressed', 'anxious', 'worried', 'nervous', 'overwhelmed', 
                        'pressure', 'tension', 'panic', 'burden', 'exhausted'],
            'fear': ['scared', 'afraid', 'fear', 'terrified', 'worried', 'nervous', 
                    'anxious', 'panic', 'frightened'],
            'surprise': ['surprised', 'shocked', 'amazed', 'wow', 'incredible', 
                        'unbelievable', 'unexpected'],
            'neutral': ['okay', 'fine', 'normal', 'usual', 'regular', 'typical']
        }
        
        self.stop_words = set(stopwords.words('english'))
    
    def preprocess_text(self, text):
        # Convert to lowercase and remove special characters
        text = re.sub(r'[^a-zA-Z\s]', '', text.lower())
        
        # Tokenize and remove stop words
        tokens = word_tokenize(text)
        filtered_tokens = [word for word in tokens if word not in self.stop_words]
        
        return filtered_tokens
    
    def detect_emotion(self, text):
        tokens = self.preprocess_text(text)
        emotion_scores = {}
        
        # Calculate emotion scores based on keyword matches
        for emotion, keywords in self.emotion_patterns.items():
            score = 0
            for token in tokens:
                if token in keywords:
                    score += 1
            emotion_scores[emotion] = score
        
        # Find dominant emotion
        if max(emotion_scores.values()) == 0:
            return 'neutral', 0.5
        
        dominant_emotion = max(emotion_scores, key=emotion_scores.get)
        confidence = min(emotion_scores[dominant_emotion] / len(tokens), 1.0)
        
        return dominant_emotion, confidence

class ResponseGenerator:
    def __init__(self):
        self.responses = {
            'happy': [
                "That's wonderful to hear! 😊 Your positivity is contagious!",
                "I'm so glad you're feeling happy! Keep spreading those good vibes!",
                "Your happiness makes my day brighter! What's been going well for you?",
                "That's fantastic! I love hearing when things are going great!"
            ],
            'sad': [
                "I'm sorry you're feeling down. 💙 Remember, it's okay to feel sad sometimes.",
                "I hear you, and your feelings are valid. Would you like to talk about what's bothering you?",
                "Sending you virtual hugs. 🤗 Tomorrow can be a better day.",
                "I'm here for you. Sometimes talking through sadness can help lighten the load."
            ],
            'angry': [
                "I can sense your frustration. Take a deep breath with me... inhale... exhale. 😌",
                "Anger is a valid emotion. What's causing these feelings? Let's work through it together.",
                "It sounds like something really upset you. Want to vent about it? I'm listening.",
                "When we're angry, sometimes stepping back helps. What would make you feel better right now?"
            ],
            'stressed': [
                "It sounds like you're dealing with a lot right now. 🌸 Let's try some calming techniques.",
                "Stress can feel overwhelming. Try the 4-7-8 breathing: breathe in for 4, hold for 7, out for 8.",
                "You're stronger than you think. What's one small thing you can do today to reduce stress?",
                "Take it one step at a time. 🌱 What's the most important thing on your mind right now?"
            ],
            'fear': [
                "Fear is natural, and you're brave for acknowledging it. 💪 What's worrying you?",
                "It's okay to feel scared sometimes. You're not alone in this feeling.",
                "Fear often feels bigger than it actually is. Let's break down what's troubling you.",
                "You've overcome challenges before, and you can do it again. What support do you need?"
            ],
            'surprise': [
                "Wow, sounds like something unexpected happened! 🌟 Tell me more!",
                "Life is full of surprises! Is this a good surprise or challenging one?",
                "That must have caught you off guard! How are you processing this?",
                "Surprises can be exciting or overwhelming. How are you feeling about it?"
            ],
            'neutral': [
                "I'm here and ready to chat! What's on your mind today?",
                "How are you doing? I'm here to listen and support you.",
                "Thanks for sharing with me. What would you like to talk about?",
                "I'm glad you're here. How can I help brighten your day?"
            ]
        }
    
    def generate_response(self, emotion, confidence, user_message):
        base_responses = self.responses.get(emotion, self.responses['neutral'])
        response = random.choice(base_responses)
        
        # Add personalized touches based on confidence
        if confidence > 0.7:
            if emotion == 'stressed':
                response += "\n\n💡 Quick stress relief tip: Try naming 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, and 1 you can taste."
            elif emotion == 'sad':
                response += "\n\n🌈 Remember: This feeling is temporary. You've gotten through difficult times before."
            elif emotion == 'angry':
                response += "\n\n🧘‍♀️ When anger peaks, try counting to 10 or taking a short walk. Your mental health matters."
        
        return response

# Initialize components
emotion_detector = EmotionDetector()
response_generator = ResponseGenerator()

# Store conversation history (in production, use a proper database)
conversation_history = []



@app.route('/history', methods=['GET'])
def get_history():
    return jsonify(conversation_history[-10:])  # Return last 10 conversations

@app.route('/emotions/stats', methods=['GET'])
def emotion_stats():
    if not conversation_history:
        return jsonify({'message': 'No conversation data yet'})
    
    emotions = [entry['detected_emotion'] for entry in conversation_history]
    emotion_counts = {}
    
    for emotion in emotions:
        emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
    
    return jsonify({
        'total_conversations': len(conversation_history),
        'emotion_distribution': emotion_counts,
        'most_common_emotion': max(emotion_counts, key=emotion_counts.get) if emotion_counts else None
    })

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Emotional Chatbot API is running!'})
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json(silent=True)  # ✅ safe mode
        if not data or 'message' not in data:
            return jsonify({'error': 'Invalid request. Expected JSON with a "message" field.'}), 400

        user_message = data['message'].strip()
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400

        # Detect emotion
        emotion, confidence = emotion_detector.detect_emotion(user_message)

        # Generate adaptive response
        bot_response = response_generator.generate_response(emotion, confidence, user_message)

        # Store conversation
        conversation_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_message': user_message,
            'detected_emotion': emotion,
            'confidence': round(confidence, 2),
            'bot_response': bot_response
        }
        conversation_history.append(conversation_entry)

        return jsonify({
            'response': bot_response,
            'detected_emotion': emotion,
            'confidence': round(confidence, 2),
            'timestamp': conversation_entry['timestamp']
        })

    except Exception as e:
        print("❌ Backend error:", str(e))  # debug log
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500


if __name__ == '__main__':
    print("🤖 Starting Emotional Chatbot...")
    print("🔗 API will be available at: http://localhost:5000")
    print("📱 Test endpoints:")
    print("   POST /chat - Send a message")
    print("   GET /history - Get conversation history")
    print("   GET /emotions/stats - Get emotion statistics")
    
    app.run(debug=True, host='127.0.0.1', port=5000)