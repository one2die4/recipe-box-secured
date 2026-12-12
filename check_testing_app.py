"""Unit 1 Lesson 9: a second app for testing, built from the same codebase.

Run from the project folder:  python check_testing_app.py

Creates the app with the testing configuration, gives it a fresh throwaway
database, drives register-then-login through the test client, and shows that
the development database was not touched.
"""

import os

from app import create_app
from app.extensions import db

def row_counts(app):
    with app.app_context():
        conn = db.engine.connect()
        users = conn.execute(db.text("SELECT COUNT(*) FROM users")).scalar_one()
        recipes = conn.execute(db.text("SELECT COUNT(*) FROM recipes")).scalar_one()
        conn.close()
    return users, recipes

dev_app = create_app("development")
test_app = create_app("testing")
test_db = test_app.config["DATABASE"]
print("development database:", dev_app.config["DATABASE"])
print("testing database:    ", test_db)

dev_before = row_counts(dev_app)

if os.path.exists(test_db):
    os.remove(test_db)  # throwaway: every run starts empty

with test_app.app_context():
    db.create_all()
client = test_app.test_client()
credentials = {"username": "tester", "password": "tester-pass-123"}
r = client.post("/register", json=credentials)
print("register:", r.status_code, r.get_json())
r = client.post("/login", json=credentials)
print("login:", r.status_code, "token issued" if r.status_code == 200 else r.get_json())

dev_after = row_counts(dev_app)
print("development rows (users, recipes) before/after:", dev_before, dev_after)
print("testing rows (users, recipes):", row_counts(test_app))
print("development data untouched:", dev_before == dev_after)
