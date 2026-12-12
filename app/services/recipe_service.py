"""Business rules for recipes: who may see, create, change and delete what."""

from .. import models
from . import ServiceError
from ..extensions import db
from ..models import Recipe, User


def is_owner_or_admin(user, recipe):
    return user is not None and (
        user["id"] == recipe.user.id or user["role"] == "admin"
    )


def _recipe_to_dict(recipe: Recipe):
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "difficulty": recipe.difficulty,
        "is_public": bool(recipe.is_public),
        "user_id": recipe.user_id,
    }

def list_recipes(user):
    """Public recipes for everyone; a logged-in user also sees their own private
    ones; an admin sees everything."""
    if user is None:
        rows = (
            Recipe.query.filter_by(is_public=True)
            .order_by(Recipe.id.asc())
            .all()
        )
    elif user["role"] == "admin":
        rows = models.all_recipes()
    else:
        rows = models.recipes_visible_to(user["id"])

    # rows may be ORM objects (Recipe) or dicts from older helpers
    result = []
    for r in rows:
        if isinstance(r, Recipe):
            result.append(_recipe_to_dict(r))
        else:
            # fallback for legacy dict rows
            result.append(models.recipe_to_dict(r))
    return result


def get_recipe(recipe_id, user):
    recipe = Recipe.query.get(recipe_id)
    if recipe is None:
        raise ServiceError("recipe not found", 404)
    if not recipe.is_public:
        if user is None:
            raise ServiceError("authentication required", 401)
        if not is_owner_or_admin(user, recipe):
            raise ServiceError("this recipe is private", 403)
    return _recipe_to_dict(recipe)


def create_recipe(data, user):
    if not data or not data.get("title") or not data.get("ingredients"):
        raise ServiceError("title and ingredients are required", 400)

    recipe = Recipe(
        title=data["title"],
        ingredients=data["ingredients"],
        instructions=data.get("instructions", ""),
        is_public=data.get("is_public", True),
        user_id=user["id"],
    )

    db.session.add(recipe)
    db.session.commit()

    return _recipe_to_dict(recipe)


def update_recipe(recipe_id, data, user):
    recipe = Recipe.query.get(recipe_id)
    if recipe is None:
        raise ServiceError("recipe not found", 404)
    if not is_owner_or_admin(user, recipe):
        raise ServiceError("you can only edit your own recipes", 403)
    if not data:
        raise ServiceError("a JSON body is required", 400)

    for column in ("title", "ingredients", "instructions"):
        if column in data:
            setattr(recipe, column, data[column])

    if "is_public" in data:
        recipe.is_public = bool(data["is_public"])

    if not any(
        field in data
        for field in ("title", "ingredients", "instructions", "is_public")
    ):
        raise ServiceError("nothing to update", 400)

    try:
        db.session.commit()
    except Exception:
        raise ServiceError("a recipe with that title already exists", 409)

    return _recipe_to_dict(recipe)


def delete_recipe(recipe_id, user):
    recipe = Recipe.query.get(recipe_id)
    if recipe is None:
        raise ServiceError("recipe not found", 404)
    if not is_owner_or_admin(user, recipe):
        raise ServiceError("you can only delete your own recipes", 403)

    db.session.delete(recipe)
    db.session.commit()