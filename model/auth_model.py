import re
from flask import request

import jwt
import psycopg2
from psycopg2.extras import RealDictCursor
import sys
import json
from flask import make_response
from datetime import datetime, timedelta, timezone
import re
import jwt
from flask import request, make_response
from functools import wraps


class auth_model():
    def __init__(self):
        self.conn = None
        self.cur = None
        try:
            self.conn = psycopg2.connect(
                database="flask_mv",
                user="postgres",
                password="admin",
                host="localhost",
                port=5432
            )
            # This line is the fix for the dictionary error
            self.conn.autocommit=True
            self.cur = self.conn.cursor(cursor_factory=RealDictCursor)
            print("Connection successful")

        except Exception as e:
            print(f"CRITICAL ERROR: Could not connect to database.\n{e}")
            # In a real app, you might want to raise an error here
            # so the app doesn't try to continue without a DB.

    def token_auth(self, endpoint):
        def inner1(func):
            @wraps(func)
            def inner2(*args, **kwargs):
                authorization = request.headers.get("authorization")

                if authorization and re.match(r"^Bearer\s+(.+)$", authorization):
                    try:
                        token = authorization.split(" ")[1]
                        decoded = jwt.decode(token, 'ashish', algorithms=["HS256"])

                        # 1. Get the user's role from the token
                        user_role = str(decoded['payload']['role_id'])

                        # 2. Check if this endpoint exists and which roles can access it
                        query = "SELECT roles FROM accessibility_view WHERE endpoint=%s"
                        self.cur.execute(query, (endpoint,))  # Added the endpoint parameter here
                        result = self.cur.fetchone()
                        print(result)# fetchone() is better for a single endpoint check

                        if result:
                            # Assuming 'roles' is stored as a string like "1,2,3" or JSON
                            allowed_roles = result['roles']

                            if user_role in allowed_roles:
                                # SUCCESS: Role is authorized for this endpoint
                                return func(decoded, *args, **kwargs)
                            else:
                                return make_response({"error": "Access denied for your role"}, 403)
                        else:
                            return make_response({"error": "Unknown endpoint configuration"}, 404)

                    except jwt.ExpiredSignatureError:
                        return make_response({"error": "Token has expired"}, 401)
                    except jwt.InvalidTokenError:
                        return make_response({"error": "Invalid token"}, 401)
                else:
                    return make_response({"error": "Authorization header missing"}, 401)

            return inner2

        return inner1
