from flask import Blueprint, render_template, redirect, url_for, flash

from services.public_category_service import PublicCategoryService


category_bp = Blueprint("category", __name__)


@category_bp.route("/categories")
def category_page():
    """
    Shows all public destination categories.
    """

    categories = PublicCategoryService.get_categories_with_destination_count()

    return render_template(
        "user/categories.html",
        title="Destination Categories",
        categories=categories
    )


@category_bp.route("/categories/<category_id>")
def category_destinations(category_id):
    """
    Shows destinations related to one selected category.
    """

    category, destinations = PublicCategoryService.get_category_and_destinations(
        category_id
    )

    if not category:
        flash("Category not found.", "error")
        return redirect(url_for("category.category_page"))

    return render_template(
        "user/category_destinations.html",
        title=category.get("category_name", "Category Destinations"),
        category=category,
        destinations=destinations
    )