from flask import Flask, render_template
app = Flask(__name__)
@app.get('/')
def home():
    return render_template('index.html')
@app.get('/health')
def health():
    return {'status':'ok','version':3}
if __name__ == '__main__':
    app.run(port=5000)
