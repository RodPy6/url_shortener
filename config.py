import os


# APP HOST
FLASK_HOST = os.environ.get("FLASK_HOST", "0.0.0.0")

# mysql credentials
DB_HOST = os.environ["DB_HOST"]
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]
DB_NAME = os.environ["DB_NAME"]

CENTRAL_DB_HOST = os.environ["CENTRAL_DB_HOST"]
CENTRAL_DB_NAME = os.environ["CENTRAL_DB_NAME"]

AUTH_DB_NAME = os.environ["AUTH_DB_NAME"]

# flask
FLASK_SECRET_KEY = os.environ["FLASK_SECRET_KEY"]
SESSION_COOKIE_DOMAIN = os.environ["SESSION_COOKIE_DOMAIN"]

# domain used for redirection
ACTIVE_DOMAIN = os.environ["ACTIVE_DOMAIN"]
AUTH_REDIRECT_URL = os.environ["AUTH_REDIRECT_URL"]

