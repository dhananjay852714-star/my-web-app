import os
import psycopg2
from flask import Flask, render_template, request, redirect 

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
        
        return render_template('welcome.html', name=name)
    except Exception as e:
        return f"<h1>Error aaya:</h1> {str(e)}<br><a href='/'>Try again</a>"
@app.route('/calculate-land', methods=['POST'])
def calculate_land():
    try:
        # यूजर द्वारा डाला गया पासवर्ड ले लिया
        entered_password = request.form.get('password')

        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        
        # डेटाबेस से चेक करेंगे कि इस पासवर्ड वाला यूजर कौन है और उसका नाम क्या है
        cur.execute("SELECT name FROM users WHERE password = %s", (entered_password,))
        user_data = cur.fetchone()
        
        cur.close()
        conn.close()

        # अगर पासवर्ड गलत निकला या डेटाबेस में नहीं मिला
        if not user_data:
            return render_template('welcome.html', error="⚠️ पासवर्ड गलत है! कृपया पुनः प्रयास करें या <a href='/' style='color: blue;'>दोबारा रजिस्टर करें</a>।")

        # अगर पासवर्ड सही है, तो डेटाबेस से नाम मिल गया!
        db_name = user_data[0]

        # यूजर के इनपुट लेना (खाली होने पर 0 मान लेगा)
        hand_val = float(request.form.get('hand') or 0)
        de_val = float(request.form.get('de') or 0)
        hec_val = float(request.form.get('hec') or 0)
        ae_val = float(request.form.get('ae') or 0)

        # लग्गी का हिसाब (R = hand ** 2)
        R = (hand_val ** 2) if hand_val > 0 else 1.0

        # तेरा कैलकुलेशन लॉजिक (धुर निकालने का)
        D = 193.6/ R 
        H = 47838.56/ R
        A = 19360/ R 
        total_dhur = (D * de_val)+ (H *hec_val)+( A  * ae_val)
        
        # हिंदी में आउटपुट मैसेज
        result_msg = f"आपके पास {round(total_dhur, 2)} धुर जमीन है।"
        
        # डेटाबेस से निकाले गए असली नाम (`db_name`) और रिजल्ट के साथ पेज वापस भेजेंगे
        return render_template('welcome.html', name=db_name, result=result_msg)

    except Exception as e:
        return render_template('welcome.html', error=f"कैलकुलेशन में गड़बड़ है: {str(e)}")

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def fetch_all_messages():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT name, message FROM chat ORDER BY id ASC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def insert_message(sender, msg):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO chat (name, message) VALUES (%s, %s)",
        (sender, msg)
    )
    conn.commit()
    cur.close()
    conn.close()

@app.route("/a", methods=["GET", "POST"])
def route_a():
    if request.method == "POST":
        msg = request.form.get("message", "").strip()
        if msg:
            insert_message("a", msg)
        return redirect("/a")

    messages = fetch_all_messages()
    return render_template("a.html", messages=messages)

@app.route("/d", methods=["GET", "POST"])
def route_d():
    if request.method == "POST":
        msg = request.form.get("message", "").strip()
        if msg:
            insert_message("d", msg)
        return redirect("/d")

    messages = fetch_all_messages()
    return render_template("d.html", messages=messages)

if __name__ == '__main__':
    app.run()
