from flask import Flask, request, jsonify
import requests
from bs4 import BeautifulSoup
import os

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        "message": "أداة البحث في الويب تعمل بنجاح",
        "usage": "استخدم POST /search مع بيانات JSON تحتوي على url و keyword"
    })

@app.route('/search', methods=['POST'])
def search():
    try:
        # استلام البيانات
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "الرجاء إرسال بيانات JSON"}), 400
            
        url = data.get('url')
        keyword = data.get('keyword')
        
        if not url or not keyword:
            return jsonify({"error": "الرجاء إرسال url و keyword"}), 400
        
        # جلب محتوى الصفحة
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # تحليل الصفحة
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # استخراج النص
        text = soup.get_text()
        
        # البحث عن الكلمة
        found = keyword.lower() in text.lower()
        
        # نتيجة البحث
        result = {
            "success": True,
            "url": url,
            "keyword": keyword,
            "found": found,
            "content_length": len(text)
        }
        
        return jsonify(result)
        
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"خطأ في جلب الصفحة: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": f"خطأ غير متوقع: {str(e)}"}), 500

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "الصفحة غير موجودة"}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({"error": "خطأ داخلي في الخادم"}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port, debug=False)
