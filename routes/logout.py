from flask import Blueprint, session, redirect, url_for

logout_bp = Blueprint("logout", __name__)


@logout_bp.route("/logout")
def logout():

    # Clear login session
    session.clear()

    # Redirect to login page
    return redirect(url_for("auth.login"))