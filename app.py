from flask import Flask

app = Flask(__name__)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/books")
def books():
    return{"books": [{"title": "xyz", "author": "abc"}]}