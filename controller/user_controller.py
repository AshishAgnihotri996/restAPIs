import imp
import flask
from flask import request, send_file
from app import app
from model.user_model import user_model
# from model.auth_model import auth_model
import os
from datetime import datetime
obj = user_model()
# auth = auth_model()
from flask import request, jsonify


@app.route("/user/getall")
# The endpoint for token_auth() is automatically getting calculated in the auth_model.token_auth() method
# @auth.token_auth()
def all_users():
    # res = flask.Response(obj.all_user_model())
    # res.headers["Content-type"] = "application/json"
    return obj.all_user_model()

@app.route("/user/addone", methods=["POST"])
def add_user():
    print(request.form)
    return obj.add_user_model(request.form)

@app.route("/user/addmultiple", methods=["POST"])
def add_multiple_users():
    return obj.add_multiple_users_model(request.json)

@app.route("/user/delete/<id>", methods=["DELETE"])
def delete_user(id):
    return obj.delete_user_model(id)

@app.route("/user/update", methods=["PUT"])
def update_user():
    return obj.update_user_model(request.form)

@app.route("/user/patch/<id>", methods=["PATCH"])
def user_patch_controller(id):
    return obj.user_patch_model(request.form,id)

@app.route("/user/getall/limit/<limit>/page/<offset>", methods=["get"])
def pagination(offset, limit):
    return obj.pagination_model(offset, limit)

@app.route("/user/<uid>/avatar/upload", methods=["PATCH"])
def upload_avatar(uid):
    file = request.files['avatar']
    new_filename =  str(datetime.now().timestamp()).replace(".", "") # Generating unique name for the file
    split_filename = file.filename.split(".") # Spliting ORIGINAL filename to seperate extenstion
    ext_pos = len(split_filename)-1 # Canlculating last index of the list got by splitting the filname
    ext = split_filename[ext_pos] # Using last index to get the file extension
    db_path = f"uploads/{new_filename}.{ext}"
    file.save(f"uploads/{new_filename}.{ext}")
    return obj.upload_avatar_model(uid, db_path)

@app.route("/user/avatar/<uid>", methods=["GET"])
def get_avatar(uid):
    data = obj.get_avatar_path_model(uid)
    root_dir = os.path.dirname(app.instance_path)
    return send_file(f"{root_dir}{data['payload'][0]['avatar']}")

@app.route("/user/login")
def user_login():
    auth_data = request.authorization
    return obj.user_login_model(auth_data['username'], auth_data['password'])

# @app.route("/user/<uid>/upload/avatar",methods=["PUT"])
# def user_upload_avatar_controller(uid):
#     file = request.files['avatar']
#     # file.save(f"uploads/{file.filename}")
#     datetime.now()
#     uniquefilename =  str(datetime.now().timestamp()).replace(",","")
#     return str(file.filename).split()
@app.route("/uploads/<filename>")
def user_getavatar_controller(filename):
    return send_file(f"uploads/{filename}")




@app.route("/user/login", methods=["POST"])
def user_login_controller():
    # Capture the response object directly without unpacking
    response = obj.user_login_model(request.form)
    return response
