from flask import Blueprint, render_template

# ============================================================
# SETTINGS BLUEPRINT
# ============================================================

settings_bp = Blueprint(
    "settings",
    __name__
)


# ============================================================
# SETTINGS PAGE
# ============================================================

@settings_bp.route("/settings")
def settings():
    return render_template("settings.html")