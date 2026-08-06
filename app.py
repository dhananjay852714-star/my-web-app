import os
import psycopg2
from flask import Flask, render_template, request

app = Flask(__name__)

DATABASE_URL = os.environ.get('DATABASE_URL')

@app.route('/')
def home():
    # Ye ab templates folder se index.html uthayega
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    try:
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        mobile = request.form.get('mobile')

        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        cur.execute("INSERT INTO users (name, email, password, mobile) VALUES (%s, %s, %s, %s)",
                    (name, email, password, mobile))
        conn.commit()
        cur.close()
        conn.close()
        
        return f"<br><center><font face='Cooper' color='Red'><h5> WELCOME, {name}!! </h5></font></center><br><font face='Cooper' color='Red'><marquee><h6>This is world of Dhananjay.!!</h6></marquee></font>"
    
    except Exception as e:
        return f"<h1>Error aaya:</h1> {str(e)}<br><a href='/'>Try again</a>"
@app.route('/calculate-land', methods=['POST'])
def calculate_land():
    try:
        # इनपुट वैल्यू लेना
        hand_val = float(request.form.get('hand') or 0)
        de_val = float(request.form.get('de') or 0)
        hec_val = float(request.form.get('hec') or 0)
        ae_val = float(request.form.get('ae') or 0)

        # लग्गी का हिसाब
        R = (hand_val ** 2) if hand_val > 0 else 1.0

        # तेरा कैलकुलेशन लॉजिक (धुर निकालने का)
        D = (de_val * 193.6) / R if de_val > 0 else 0
        total_dhur = D + hec_val + ae_val  # (यहाँ अपना पूरा फॉर्मूला सेट कर लेना)
        
        # 🟢 हिंदी में आउटपुट मैसेज सेट कर दिया
        result_msg = f"आपके पास {round(total_dhur, 2)} धुर जमीन है।"
        
        # उसी पेज पर वापस भेजेंगे और साथ में नाम और रिजल्ट दोनों देंगे
        return render_template('welcome.html', name="Dhananjay", result=result_msg)

    except Exception as e:
        return render_template('welcome.html', result=f"कैलकुलेशन में कुछ गड़बड़ है: {str(e)}")
        

if __name__ == '__main__':
    app.run()
