import os


# mysql credentials
DB_HOST = os.environ["URL_DB_HOST"]
DB_USER = os.environ["URL_DB_USER"]
DB_PASSWORD = os.environ["URL_DB_PASSWORD"]
DB_NAME = os.environ["URL_DB_NAME"]

CENTRAL_DB_HOST = os.environ["CENTRAL_DB_HOST"]
CENTRAL_DB_USER = os.environ["CENTRAL_DB_USER"]
CENTRAL_DB_PASSWORD = os.environ["CENTRAL_DB_PASSWORD"]
CENTRAL_DB_NAME = os.environ["CENTRAL_DB_NAME"]

AUTH_DB_NAME = os.environ["AUTH_DB_NAME"]

# flask
FLASK_SECRET_KEY = os.environ["FLASK_SECRET_KEY"]
SESSION_COOKIE_DOMAIN = ".nikiforos.vip"

# domain used for redirection
ACTIVE_DOMAIN = "https://url.nikiforos.vip/"
AUTH_REDIRECT_URL = "https://nikiforos.vip/auth"
