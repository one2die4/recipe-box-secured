"""Users and recipes.

The ORM classes below match the existing tables column for column.
"""

from .extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.Text, nullable=False, unique=True)
    password_hash = db.Column(db.Text, nullable=False)
    role = db.Column(db.Text, nullable=False, default="user")
    recipes = db.relationship("Recipe", back_populates="user")

    def __repr__(self):
        return f"<User {self.id} {self.username}>"


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.Text, nullable=False, unique=True)
    ingredients = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text, nullable=False, default="")
    difficulty = db.Column(db.String(20), nullable=False, default="easy")
    is_public = db.Column(db.Integer, nullable=False, default=1)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
    )

    user = db.relationship("User", back_populates="recipes")

class DuplicateError(Exception):
    """A UNIQUE column (username, recipe title) already holds this value."""


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "user_id": row["user_id"],
    }


def user_to_dict(row):
    # Never include password_hash in a response.
    return {"id": row["id"], "username": row["username"], "role": row["role"]}
