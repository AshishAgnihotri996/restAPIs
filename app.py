from flask import Flask
app = Flask(__name__)
from controller import *
@app.route("/")
def welcome():
    return 'hello world'

@app.route("/home")
def homepage():
    return 'this is home page test'

