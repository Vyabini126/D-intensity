from flask import Flask, render_template, request, redirect, url_for, session
import subprocess  # Add this import
app = Flask(__name__)

@app.route('/')
def index():
   return render_template('index.html', show_join_now='show_join_now' in session)

@app.route('/game', methods=['POST'])
def game():
    try:
        # Execute the ai.py script
        result = subprocess.run(['python', 'ai.py'], capture_output=True, text=True, check=True)
        output = result.stdout
    except subprocess.CalledProcessError as e:
        output = f"Error occurred: {e.stderr}"
    
    # Render the output on a new page
    return f"<h1>Script Output:</h1><pre>{output}</pre>"

@app.route('/get_started', methods=['GET', 'POST'])
def get_started():
    return render_template('getstarted.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    # session['show_join_now'] = False
    return render_template('Login.html')

@app.route('/home', methods=['GET', 'POST'])
def home():
    # session['show_join_now'] = False
    return render_template('home.html')

@app.route('/shoulder', methods=['GET', 'POST'])
def shoulder():
    # session['show_join_now'] = False
    return render_template('shoulder.html')

@app.route('/Youtube')
def Youtube_play():
    return render_template('youtubelink.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0',port=5000,debug=True)
    