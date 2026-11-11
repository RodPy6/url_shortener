import os
import brain
import config
import url_shortener_db
import url_shortener_i18n
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from exceptions import DatabaseError, OopsMyFaultError, InputError, URLCheckError, NonExistentURLError


app = Flask(__name__)
app.secret_key = os.getenv("NIKIFOROS_FLASK_SECRET_KEY")
app.config["SESSION_COOKIE_DOMAIN"] = config.SESSION_COOKIE_DOMAIN
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

url_shortener_i18n.init_app(app)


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


@app.errorhandler(404)
def not_found(e):
    return render_template("url_shortener404.html"), 404


@app.before_request
def protect_routes():
    public_endpoints = ["url_shortener",
                        "redirection_service",
                        "static",
                        "failed_request",
                        "try_again"]

    if request.endpoint not in public_endpoints and not session.get("user_id"):
        return redirect(url_for("url_shortener"))


@app.route("/")
def default_search_redirection():
    return redirect(url_for("url_shortener"))


@app.route("/url_shortener")
def url_shortener():
    if not session.get("user_id"):
        return redirect(config.AUTH_REDIRECT_URL)

    urls = brain.display_urls(session["user_id"])

    return render_template("url_shortener.html", urls=urls)


@app.route("/add_url", methods=["POST"])
def add_url():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(config.AUTH_REDIRECT_URL)

    data = request.form
    url = data.get("input_url")

    brain.create_short_url(user_id, url)
    flash("Ο σύνδεσμος δημιουργήθηκε.", "success")
    return redirect(url_for("url_shortener"))


@app.route("/delete_url", methods=["POST"])
def delete_url():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(config.AUTH_REDIRECT_URL)

    data = request.form
    url_id = data.get("url_id")
    url_shortener_db.delete_url(user_id, url_id)
    flash("Ο σύνδεσμος διαγράφηκε.", "success")
    return redirect(url_for("url_shortener"))


@app.route("/<short_url>")
def redirection_service(short_url):
    try:
        original_url = url_shortener_db.fetch_original_by_short_url(short_url)
        return redirect(original_url)

    except NonExistentURLError:
        return abort(404)
    except DatabaseError:
        flash("Request failed.", "error")
        session["failed_request_url"] = short_url
        return redirect(url_for("failed_request"))


@app.route("/failed_request")
def failed_request():
    if not session.get("failed_request_url"):
        return redirect(url_for("url_shortener"))

    return render_template("failed_request.html")


@app.route("/try_again")
def try_again():
    if not session.get("failed_request_url"):
        return redirect(url_for("url_shortener"))
    url = session.get("failed_request_url")
    session.pop("failed_request_url", None)
    return redirect(f"{config.ACTIVE_DOMAIN+url}")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002, debug=False)
