"""Fills the database and Firebase with 50 sample users for local use. The first 9 are admins.

It writes to the database itself, because the API lets nobody but an admin create an admin.
It needs flask_project/.env, PostgreSQL and Redis, the same as the Flask server.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "flask_project"))

from flask_app.app import app, bcrypt
from flask_app.authentication import auth
from flask_app.models import UserData, Users, db


cities = ["Madurai", "Chennai", "Bangalore", "Coimbatore"]

with app.app_context():
    for i in range(1, 51):
        usertype = "admin" if i < 10 else "normal"
        email = f"{usertype}_user_{i}@gmail.com"

        if Users.query.filter_by(email=email).first():
            print("Already there:", email)
            continue

        password = bcrypt.generate_password_hash(f"{usertype}userpass{i}").decode("utf-8")
        try:
            auth.create_user_with_email_and_password(email, password)
        except Exception as error:
            print("Firebase refused", email, error)
            continue

        user = Users(email=email, fullname=f"{usertype} user {i}", password=password)
        db.session.add(user)
        db.session.flush()  # gives the user an id
        db.session.add(UserData(
            username=f"{usertype}user{i}",
            userage=random.randint(18, 30),
            usercity=random.choice(cities),
            usertype=usertype,
            users_id=user.id,
        ))
        db.session.commit()
        print("Created:", email)
