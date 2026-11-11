import config
import secrets
import url_shortener_db
from exceptions import UnavailableURLError, DatabaseError


def create_short_url(user_id: int, url: str):
    for i in range(10):
        try:
            short_url = secrets.token_urlsafe(6)
            url_shortener_db.insert_url(user_id, url, short_url)
            return True
        except UnavailableURLError:
            continue
    raise DatabaseError("Could not create short url")



def display_urls(user_id: str):
    results = url_shortener_db.fetch_urls_by_user_id(user_id)
    if not results:
        return []

    final_url_data = []
    for result in results:
        short_url = result[2]
        short_url = f"{config.ACTIVE_DOMAIN}{short_url}"
        final_url_data.append([result[0], result[1], short_url])
    return final_url_data
