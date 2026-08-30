from flask import Blueprint, render_template, session, request, redirect, url_for, flash

from services.admin_service import AdminService
from services.destination_admin_service import DestinationAdminService
from services.category_admin_service import CategoryAdminService
from services.user_admin_service import UserAdminService
from utils.auth_decorators import admin_required


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    dashboard_data = AdminService.get_dashboard_data()

    return render_template(
        "admin/dashboard.html",
        title="Admin Dashboard",
        dashboard_data=dashboard_data,
        admin_name=session.get("user_name")
    )


# =========================
# Destination Management
# =========================

@admin_bp.route("/destinations")
@admin_required
def manage_destinations():
    destinations = DestinationAdminService.get_all_destinations()

    return render_template(
        "admin/destinations.html",
        title="Manage Destinations",
        destinations=destinations,
        admin_name=session.get("user_name")
    )


@admin_bp.route("/destinations/add", methods=["GET", "POST"])
@admin_required
def add_destination():
    categories = CategoryAdminService.get_active_categories()

    if request.method == "POST":
        result = DestinationAdminService.add_destination(request.form)

        if result["success"]:
            flash(result["message"], "success")
            return redirect(url_for("admin.manage_destinations"))

        flash(result["message"], "error")

    return render_template(
        "admin/destination_form.html",
        title="Add Destination",
        form_title="Add New Destination",
        button_text="Add Destination",
        destination=None,
        categories=categories,
        action_url=url_for("admin.add_destination"),
        admin_name=session.get("user_name")
    )


@admin_bp.route("/destinations/edit/<destination_id>", methods=["GET", "POST"])
@admin_required
def edit_destination(destination_id):
    destination = DestinationAdminService.get_destination_by_id(destination_id)
    categories = CategoryAdminService.get_active_categories()

    if not destination:
        flash("Destination not found.", "error")
        return redirect(url_for("admin.manage_destinations"))

    if request.method == "POST":
        result = DestinationAdminService.update_destination(
            destination_id,
            request.form
        )

        if result["success"]:
            flash(result["message"], "success")
            return redirect(url_for("admin.manage_destinations"))

        flash(result["message"], "error")

    return render_template(
        "admin/destination_form.html",
        title="Edit Destination",
        form_title="Edit Destination",
        button_text="Update Destination",
        destination=destination,
        categories=categories,
        action_url=url_for("admin.edit_destination", destination_id=destination_id),
        admin_name=session.get("user_name")
    )


@admin_bp.route("/destinations/delete/<destination_id>", methods=["POST"])
@admin_required
def delete_destination(destination_id):
    result = DestinationAdminService.delete_destination(destination_id)

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(url_for("admin.manage_destinations"))


# =========================
# Category Management
# =========================

@admin_bp.route("/categories")
@admin_required
def manage_categories():
    categories = CategoryAdminService.get_all_categories()

    return render_template(
        "admin/categories.html",
        title="Manage Categories",
        categories=categories,
        admin_name=session.get("user_name")
    )


@admin_bp.route("/categories/add", methods=["GET", "POST"])
@admin_required
def add_category():
    if request.method == "POST":
        result = CategoryAdminService.add_category(request.form)

        if result["success"]:
            flash(result["message"], "success")
            return redirect(url_for("admin.manage_categories"))

        flash(result["message"], "error")

    return render_template(
        "admin/category_form.html",
        title="Add Category",
        form_title="Add New Category",
        button_text="Add Category",
        category=None,
        action_url=url_for("admin.add_category"),
        admin_name=session.get("user_name")
    )


@admin_bp.route("/categories/edit/<category_id>", methods=["GET", "POST"])
@admin_required
def edit_category(category_id):
    category = CategoryAdminService.get_category_by_id(category_id)

    if not category:
        flash("Category not found.", "error")
        return redirect(url_for("admin.manage_categories"))

    if request.method == "POST":
        result = CategoryAdminService.update_category(category_id, request.form)

        if result["success"]:
            flash(result["message"], "success")
            return redirect(url_for("admin.manage_categories"))

        flash(result["message"], "error")

    return render_template(
        "admin/category_form.html",
        title="Edit Category",
        form_title="Edit Category",
        button_text="Update Category",
        category=category,
        action_url=url_for("admin.edit_category", category_id=category_id),
        admin_name=session.get("user_name")
    )


@admin_bp.route("/categories/delete/<category_id>", methods=["POST"])
@admin_required
def delete_category(category_id):
    result = CategoryAdminService.delete_category(category_id)

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(url_for("admin.manage_categories"))


# =========================
# User Management
# =========================

@admin_bp.route("/users")
@admin_required
def manage_users():
    users = UserAdminService.get_all_users()

    return render_template(
        "admin/users.html",
        title="Manage Users",
        users=users,
        admin_name=session.get("user_name"),
        current_user_id=session.get("user_id")
    )


@admin_bp.route("/users/add", methods=["GET", "POST"])
@admin_required
def add_user():
    if request.method == "POST":
        result = UserAdminService.add_user(
            form_data=request.form,
            files_data=request.files
        )

        if result["success"]:
            flash(result["message"], "success")
            return redirect(url_for("admin.manage_users"))

        flash(result["message"], "error")

    return render_template(
        "admin/user_form.html",
        title="Add User",
        form_title="Add New User",
        button_text="Add User",
        user=None,
        action_url=url_for("admin.add_user"),
        admin_name=session.get("user_name"),
        current_user_id=session.get("user_id")
    )


@admin_bp.route("/users/edit/<user_id>", methods=["GET", "POST"])
@admin_required
def edit_user(user_id):
    user = UserAdminService.get_user_by_id(user_id)

    if not user:
        flash("User not found.", "error")
        return redirect(url_for("admin.manage_users"))

    if request.method == "POST":
        result = UserAdminService.update_user(
            user_id=user_id,
            form_data=request.form,
            files_data=request.files,
            current_admin_id=session.get("user_id")
        )

        if result["success"]:
            flash(result["message"], "success")
            return redirect(url_for("admin.manage_users"))

        flash(result["message"], "error")

    return render_template(
        "admin/user_form.html",
        title="Edit User",
        form_title="Edit User",
        button_text="Update User",
        user=user,
        action_url=url_for("admin.edit_user", user_id=user_id),
        admin_name=session.get("user_name"),
        current_user_id=session.get("user_id")
    )


@admin_bp.route("/users/delete-profile-image/<user_id>", methods=["POST"])
@admin_required
def delete_user_profile_image(user_id):
    result = UserAdminService.delete_user_profile_image(user_id)

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(url_for("admin.edit_user", user_id=user_id))


@admin_bp.route("/users/delete/<user_id>", methods=["POST"])
@admin_required
def delete_user(user_id):
    result = UserAdminService.delete_user(
        user_id=user_id,
        current_admin_id=session.get("user_id")
    )

    if result["success"]:
        flash(result["message"], "success")
    else:
        flash(result["message"], "error")

    return redirect(url_for("admin.manage_users"))