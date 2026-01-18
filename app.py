#!/usr/bin/env python3
import requests
import json
from flask import Flask, request, jsonify
from flask_cors import CORS

# ========== CONFIGURATION ==========
API_URL = "https://vrinda.ekoahamdutivnasti.com/api/generate-stream"
# ===================================

app = Flask(__name__)
CORS(app)

def get_ai_response(user_query, chat_id=1):
    """Get AI response from VRINDA API."""
    
    if not user_query:
        return None
    
    # Payload with user query
    payload = {
        "messages": [
            {
                "role": "user",
                "content": user_query
            }
        ],
        "useWebSearch": False,
        "chatId": chat_id,
        "isHackerMode": False,
        "isCompanionMode": False
    }
    
    # Headers
    headers = {
        'User-Agent': "Mozilla/5.0 (Linux; Android 13; RMX3430) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Mobile Safari/537.36",
        'Content-Type': "application/json",
        'sec-ch-ua': "\"Chromium\";v=\"107\", \"Not=A?Brand\";v=\"24\"",
        'x-firebase-uid': "UmIdGWB2kTWJi2rWfV9BAtyKAuh2",
        'sec-ch-ua-mobile': "?1",
        'x-user-id': "UmIdGWB2kTWJi2rWfV9BAtyKAuh2",
        'sec-ch-ua-platform': "\"Android\"",
        'origin': "https://vrinda.ekoahamdutivnasti.com",
        'sec-fetch-site': "same-origin",
        'sec-fetch-mode': "cors",
        'sec-fetch-dest': "empty",
        'referer': "https://vrinda.ekoahamdutivnasti.com/chat",
        'accept-language': "en-IN,en-GB;q=0.9,en-US;q=0.8,en;q=0.7",
        'Cookie': "_ga=GA1.1.863772234.1766480635; cf_clearance=mBS0dQ763mvPpzPmIGr8TLP7q4.xl_KxhVd8W5jzzo8-1766480731-1.2.1.1-1nBdq7lWsFBMyR0w41oCYXkG4OUubw2Fadu2mrtmt3x00ByvdmHbCcw9wbKvauT36aPh4bnVJHSJPQiIt1kiYwDpsBqlZ4hxXNKP7QtLi0qu_8JRhrgwd7NU3Gw281kPJ_CtmH0F_PZWfM6eT0ua62mFLaLLg8xE.DiEfkHO2tXh_6TON0YgDoRl1YFDH6ww0GS_HfcG8NEys8B4iojUu1iRGQIbM2ESCirWiGIFmeE; _ga_RYW14MWN57=GS2.1.s1766480634$o1$g1$t1766480842$j57$l0$h0"
    }
    
    try:
        # Make the API request with streaming
        response = requests.post(API_URL, data=json.dumps(payload), headers=headers, stream=True)
        
        # Check if request was successful
        if response.status_code != 200:
            return None
        
        full_response = ""
        
        # Process streaming response
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                
                # Skip empty lines or SSE comments
                if not line_str or line_str.startswith(':'):
                    continue
                    
                # Check for data prefix
                if line_str.startswith('data: '):
                    json_str = line_str[6:]  # Remove 'data: ' prefix
                    
                    try:
                        if json_str == "[DONE]":
                            break
                            
                        data = json.loads(json_str)
                        
                        # Handle message chunks
                        if "content" in data:
                            content = data["content"]
                            if content:
                                full_response += content
                        elif "response" in data:
                            content = data["response"]
                            if content:
                                full_response += content
                        elif "choices" in data and data["choices"]:
                            for choice in data["choices"]:
                                if "delta" in choice and "content" in choice["delta"]:
                                    content = choice["delta"]["content"]
                                    if content:
                                        full_response += content
                                elif "message" in choice and "content" in choice["message"]:
                                    content = choice["message"]["content"]
                                    if content:
                                        full_response += content
                    
                    except json.JSONDecodeError:
                        if json_str.strip() and json_str != "[DONE]":
                            full_response += json_str
                        continue
        
        if not full_response:
            full_response = "No response received from AI"
        
        return full_response
        
    except Exception as e:
        return f"Error: {str(e)}"

@app.route('/')
def home():
    """Home endpoint - returns JSON response."""
    return jsonify({
        "reply": "Hello i am vrinda",
        "developed_by": "ERROR"
    })

@app.route('/prompt', methods=['GET'])
def prompt():
    """Get AI response for a prompt."""
    message = request.args.get('prompt', '').strip()
    
    if not message:
        return jsonify({
            "error": True,
            "message": "Please provide a prompt parameter",
            "example": "/prompt?prompt=hello"
        }), 400
    
    # Get AI response
    ai_response = get_ai_response(message)
    
    if ai_response is None:
        return jsonify({
            "error": True,
            "message": "Failed to get response from AI service"
        }), 500
    
    # Return as JSON
    return jsonify({
        "success": True,
        "prompt": message,
        "response": ai_response,
        "developed_by": "ERROR"
    })

@app.route('/chat', methods=['POST'])
def chat():
    """Chat endpoint for POST requests."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "error": True,
                "message": "Please provide JSON data"
            }), 400
        
        if 'message' not in data:
            return jsonify({
                "error": True,
                "message": "Please provide 'message' in JSON body"
            }), 400
        
        message = data['message'].strip()
        if not message:
            return jsonify({
                "error": True,
                "message": "Message cannot be empty"
            }), 400
        
        # Get AI response
        ai_response = get_ai_response(message)
        
        if ai_response is None:
            return jsonify({
                "error": True,
                "message": "Failed to get response from AI service"
            }), 500
        
        # Return as JSON
        return jsonify({
            "success": True,
            "prompt": message,
            "response": ai_response,
            "developed_by": "ERROR"
        })
    
    except Exception as e:
        return jsonify({
            "error": True,
            "message": f"Internal server error: {str(e)}"
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)