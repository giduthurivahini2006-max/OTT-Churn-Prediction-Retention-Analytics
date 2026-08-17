from flask import Blueprint, render_template, request, redirect, url_for, session, flash


# ============================================================
# BLUEPRINT
# ============================================================

auth_bp = Blueprint(
    "auth",
    __name__
)


# ============================================================
# LOGIN
# ============================================================

@auth_bp.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    # Already logged in
    if session.get("logged_in", False):

        return redirect(
            url_for("dashboard.dashboard")
        )

    # POST
    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        ).strip()

        # --------------------------------------------
        # LOGIN CREDENTIALS
        # --------------------------------------------

        if (
            username == "admin"
            and
            password == "admin123"
        ):

            # Clear old session
            session.clear()

            # Create new session
            session["logged_in"] = True
            session["username"] = username

            return redirect(
                url_for("dashboard.dashboard")
            )

        # Invalid login
        flash(
            "Invalid username or password.",
            "danger"
        )

    return render_template(
        "login.html"
    )


# ============================================================
# LOGOUT
# ============================================================

@auth_bp.route("/logout")
def logout():

    # Completely destroy session
    session.clear()

    # Send user to login
    return redirect(
        url_for("auth.login")
    )