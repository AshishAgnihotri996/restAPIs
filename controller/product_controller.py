from app import app


@app.route("/product/add")
def product():
    return 'this is product to add operation'
