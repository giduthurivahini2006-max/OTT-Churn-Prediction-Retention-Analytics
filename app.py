from flask import Flask, redirect, url_for, session, request

from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.customers import customers_bp
from routes.prediction import prediction_bp
from routes.analytics import analytics_bp
from routes.reports import reports_bp
from routes.settings import settings_bp


# ============================================================
# FLASK APP
# ============================================================

app = Flask(__name__)

app.config["SECRET_KEY"] = "OTT_CHURN_SECRET_KEY_2026"
app.config["SESSION_PERMANENT"] = False


# ============================================================
# REGISTER BLUEPRINTS
# ============================================================

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(customers_bp)
app.register_blueprint(prediction_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(reports_bp)
app.register_blueprint(settings_bp)


# ============================================================
# LOGIN PROTECTION
# ============================================================

@app.before_request
def require_login():

    # Current endpoint
    endpoint = request.endpoint

    # Pages allowed without login
    public_endpoints = {
        "auth.login",
        "auth.logout",
        "static"
    }

    # Allow login/static
    if endpoint in public_endpoints:
        return

    # Allow favicon
    if request.path == "/favicon.ico":
        return

    # Check login
    if not session.get("logged_in", False):

        return redirect(
            url_for("auth.login")
        )


# ============================================================
# HOME
# ============================================================

@app.route("/")
def index():

    if session.get("logged_in", False):

        return redirect(
            url_for("dashboard.dashboard")
        )

    return redirect(
        url_for("auth.login")
    )


# ============================================================
# ERROR HANDLERS
# ============================================================

@app.errorhandler(404)
def page_not_found(error):

    if not session.get("logged_in", False):

        return redirect(
            url_for("auth.login")
        )

    return """
    <div style="
        font-family:Arial;
        text-align:center;
        margin-top:100px;
    ">
        <h1>404</h1>
        <p>Page not found.</p>
        <a href="/dashboard">Go to Dashboard</a>
    </div>
    """, 404


@app.errorhandler(500)
def internal_error(error):

    return """
    <div style="
        font-family:Arial;
        text-align:center;
        margin-top:100px;
    ">
        <h1>500</h1>
        <p>Something went wrong.</p>
        <a href="/dashboard">Go to Dashboard</a>
    </div>
    """, 500


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )