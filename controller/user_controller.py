from app import app


@app.route("/user/signup")
def signup():
    return 'this is signup operation'