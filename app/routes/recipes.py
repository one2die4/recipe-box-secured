from flask import Blueprint, g, jsonify, request

from ..middleware import login_required
from ..services import recipe_service
from ..extensions import cache
from ..models import User

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.get("")
@cache.cached(timeout=30, query_string=True)
def list_recipes():
    return jsonify(recipe_service.list_recipes(g.current_user))


@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    return jsonify(recipe_service.get_recipe(recipe_id, g.current_user))


@recipes_bp.post("")
@login_required
def create_recipe():
    recipe = recipe_service.create_recipe(request.get_json(silent=True), g.current_user)
    return jsonify(recipe), 201

@recipes_bp.post("/debug-create")
def debug_create_recipe():
    data = {
        "title": "debug-2",  # <- change this to something new
        "ingredients": "test ingredients",
    }
    user_data = {"id": 1}
    recipe = recipe_service.create_recipe(data, user_data)

    cache.delete_memoized(list_recipes)

    return jsonify(recipe), 201
            
@recipes_bp.patch("/<int:recipe_id>")
@login_required
def update_recipe(recipe_id):
    data = request.get_json(silent=True)
    return jsonify(recipe_service.update_recipe(recipe_id, data, g.current_user))


@recipes_bp.delete("/<int:recipe_id>")
@login_required
def delete_recipe(recipe_id):
    recipe_service.delete_recipe(recipe_id, g.current_user)
    return "", 204
