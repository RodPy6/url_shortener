import brain
import config
import security
import nikiforos_i18n
import url_shortener_db
import central_intelligence
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, jsonify
from exceptions import DatabaseError, OopsMyFaultError, InputError, URLCheckError, NonExistentURLError, SecurityError

app = Flask(__name__)
app.secret_key = config.FLASK_SECRET_KEY
app.config["SESSION_COOKIE_DOMAIN"] = config.SESSION_COOKIE_DOMAIN
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

nikiforos_i18n.init_app(app)

PUBLIC_ENDPOINTS = {"url_shortener",
                    "redirection_service",
                    "failed_request",
                    "try_again",
                    "static",
                    "render_url_authenticator",
                    "url_authenticator",
                    "monitor_service_health"
                    }


@app.errorhandler(DatabaseError)
def database_error(e):
    app.logger.error(e)
    return "Κάτι πήγε στραβά.🥸", 500


@app.errorhandler(OopsMyFaultError)
def oops_fault_error(e):
    app.logger.error(e)
    return "Κάτι πήγε στραβά.🥸", 500


@app.errorhandler(InputError)
def input_error(e):
    flash(str(e), "error")
    return redirect(url_for("url_shortener"))


@app.errorhandler(URLCheckError)
def url_check_error(e):
    flash(str(e), "error")
    return redirect(url_for("url_shortener"))


@app.errorhandler(SecurityError)
def security_error(e):
    flash(str(e), "error")
    return redirect(url_for("url_shortener"))

@app.errorhandler(NonExistentURLError)
def nonexistent_url_error(e):
    flash(str(e), "error")
    return render_template("url_shortener404.html"), 404

@app.errorhandler(404)
def not_found(e):
    return render_template("url_shortener404.html"), 404


@app.before_request
def protect_routes():

    if request.endpoint not in PUBLIC_ENDPOINTS and not session.get("user_id"):
        return redirect(url_for("url_shortener"))


@app.context_processor
def context_processor():
    theme = central_intelligence.fetch_theme()
    return {"theme": theme}


@app.route("/url_shortener/monitor_service_health")
def monitor_service_health():
    return jsonify("OK"), 200


@app.route("/")
def default_search_redirection():
    return redirect(url_for("url_shortener"))


@app.route("/url_shortener", methods=["GET"])
def url_shortener():
    if not session.get("user_id"):
        return redirect(config.AUTH_REDIRECT_URL)

    new_url_password = session.get("new_url_password") if session.get("new_url_password") else None

    session.pop("new_url_password", None)
    urls = brain.display_urls(session["user_id"])
    return render_template("url_shortener.html", urls=urls, new_url_password=new_url_password)


@app.route("/add_url", methods=["POST"])
def add_url():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(config.AUTH_REDIRECT_URL)

    data = request.form
    url = data.get("input_url")
    name = data.get("url_name")
    protected_url = data.get("protected_url")

    if protected_url:
        attempts = data.get("url_access_attempts")
        url_password = brain.create_protected_short_url(user_id, url, name, attempts)
        flash("Your protected short URL has been created. This password will be displayed only once.", "success")
        session["new_url_password"] = url_password
        return redirect(url_for("url_shortener"))

    brain.create_short_url(user_id, url, name)
    flash("Ο σύνδεσμος δημιουργήθηκε.", "success")
    return redirect(url_for("url_shortener"))


@app.route("/delete_url", methods=["DELETE"])
def delete_url():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(config.AUTH_REDIRECT_URL)

    data = request.form
    url_id = data.get("url_id")
    url_shortener_db.delete_url(user_id, url_id)
    flash("Ο σύνδεσμος διαγράφηκε.", "success")
    return redirect(url_for("url_shortener"))


@app.route("/<short_url>", methods=["GET"])
def redirection_service(short_url: str):
    try:
        original_url, protected = url_shortener_db.fetch_original_by_short_url(short_url)
        if protected:
            session["protected_short_url"] = short_url
            return redirect(url_for("render_url_authenticator"))
        return redirect(original_url)

    except NonExistentURLError:
        return abort(404)
    except DatabaseError:
        flash("Request failed.", "error")
        session["failed_request_url"] = short_url
        return redirect(url_for("failed_request"))


@app.route("/render_url_authenticator")
def render_url_authenticator():
    return render_template("url_authenticator.html")


@app.route("/url_authenticator", methods=["POST"])
def url_authenticator():
    try:
        protected_short_url = session.get("protected_short_url")
        input_password = request.form.get("input_password")
        url, password_hash, attempts = url_shortener_db.fetch_original_url_password_hash_attempts(protected_short_url)
        security.password_check(input_password, password_hash)
        return redirect(url)
    except InputError:
        if attempts:
            url_shortener_db.subtract_attempt(protected_short_url)
        raise


@app.route("/failed_request", methods=["GET"])
def failed_request():
    if not session.get("failed_request_url"):
        return redirect(url_for("url_shortener"))

    return render_template("failed_request.html")


@app.route("/try_again", methods=["GET"])
def try_again():
    if not session.get("failed_request_url"):
        return redirect(url_for("url_shortener"))
    url = session.get("failed_request_url")
    session.pop("failed_request_url", None)
    return redirect(f"{config.ACTIVE_DOMAIN+url}")


@app.route("/url_shortener/erase_user_data")
def erase_user_data():
    try:
        url_shortener_db.erase_user_data(session.get("user_id"))
    except OopsMyFaultError as e:
        app.log.exception(e)
        return jsonify({"error": "Something went wrong."}), 500
    except DatabaseError:
        return jsonify({"error": "URLs failed to be deleted. They will be deleted as soon as possible."}), 500


if __name__ == "__main__":
    app.run(host=config.FLASK_HOST, port=5002, debug=False)
