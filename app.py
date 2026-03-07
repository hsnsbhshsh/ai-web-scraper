import os
import requests
from flask import Flask, request, jsonify
from bs4 import BeautifulSoup
import google.generativeai as genai

app = Flask(__name__)

# تهيئة Gemini إذا توفر المفتاح
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

@app.route('/')
def home():
    return jsonify({
        "message": "أداة البحث في الويب تعمل بنجاح!",
        "usage": "POST /search مع إرسال {url: 'https://...', keyword: 'كلمة'}"
    })

@app.route('/search', methods=['POST'])
def search():
    data = request.json
    url = data.get('url')
    keyword = data.get('keyword')
    
    if not url or not keyword:
        return jsonify({"error": "الرجاء إرسال url و keyword"}), 400
    
    try:
        # جلب محتوى الصفحة
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # استخراج النص
        text = soup.get_text()
        
        # البحث عن الكلمة
        found = keyword.lower() in text.lower()
        
        # تلخيص بالذكاء الاصطناعي (اختياري)
        summary = None
        if GEMINI_API_KEY and found:
            try:
                model = genai.GenerativeModel('gemini-pro')
                prompt = f"لخص هذا النص في جملتين:\n{text[:2000]}"
                response = model.generate_content(prompt)
                summary = response.text
            except:
                summary = "تعذر التلخيص حالياً"
        
        return jsonify({
            "url": url,
            "keyword": keyword,
            "found": found,
            "summary": summary,
            "content_length": len(text)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 10000))
    app.run(host='0.0.0.0', port=port)app.py
