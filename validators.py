import re
import ipaddress
from urllib.parse import urlsplit
from exceptions import URLCheckError, OopsMyFaultError, InputError

ALLOWED_LENGTH = 2048
ALLOWED_PORTS = [None, 443, 80]
ALLOWED_SCHEMES = ["http", "https"]
BLOCKED_HOSTS = ["localhost", "127.0.0.1", "nikiforos.vip"]

DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)"                          # whole domain max 253 chars
    r"(?:(?!-)[a-z0-9-]{1,63}(?<!-)\.)+"       # labels: 1-63 chars, no leading/trailing hyphen
    r"(?:[a-z]{2,63}|xn--[a-z0-9-]{1,59})$"    # TLD: letters, or punycode (xn--...)
)


def url_check(url):
    check_url_format(url)
    check_url_parts(url)
    return True


def check_url_format(url: str):
    if url is None:
        raise URLCheckError("URL is required")

    if not isinstance(url, str):
        raise OopsMyFaultError("Unsupported url type")

    if url.strip() == "":
        raise URLCheckError("URL is required")

    if len(url) > ALLOWED_LENGTH:
        raise URLCheckError(f"URL must be up to {ALLOWED_LENGTH} characters")

    if re.search(r"[\s<>\"']", url):
        raise URLCheckError("Prohibited characters in URL")

    return True


def check_url_parts(url: str):
    try:
        parts = urlsplit(url)
        port = parts.port

    except ValueError:
        raise URLCheckError("Invalid port")

    if port not in ALLOWED_PORTS:
        raise URLCheckError("Prohibited port in URL")

    host = parts.hostname
    if not host and not parts.scheme:
        raise URLCheckError("URL must have http:// or https://")
    if not host:
        raise URLCheckError("URL must have host")

    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError:
        raise URLCheckError("Invalid domain")

    if host_is_blocked(host):
        raise URLCheckError("Prohibited host in URL")

    if not ip_check(host):
        if not re.fullmatch(DOMAIN_RE, host):
            raise URLCheckError("Invalid domain in URL")

    scheme = parts.scheme
    if not scheme:
        raise URLCheckError("URL must have http:// or https://")
    if scheme not in ALLOWED_SCHEMES:
        raise URLCheckError("Prohibited scheme in URL")

    if parts.username or parts.password:
        raise URLCheckError("Username and password are not allowed in URL")

    return True


def host_is_blocked(host: str):
    for blocked_host in BLOCKED_HOSTS:
        if host == blocked_host or host.endswith(f".{blocked_host}"):
            return True
    return False


def ip_check(host: str):
    try:
        ip_address = ipaddress.ip_address(host)
        ip = ip_address.is_global
    except ValueError:
        ip = None

    if ip is None:
        return False

    if ip and not ip_address.is_multicast:
        return True
    raise URLCheckError("Prohibited IP address")


def id_check(id_: int, id_type: str):

    if isinstance(id_type, bool):
        raise OopsMyFaultError("No id type provided")
    if isinstance(id_, bool):
        raise InputError("Id must be an integer")

    if not isinstance(id_, int) and not isinstance(id_, str):
        raise InputError("Id must be an integer")

    if not id_ or str(id_).strip() == "":
        raise InputError(f"Enter a {id_type} id")

    try:
        id_ = int(id_)
    except ValueError:
        raise InputError("Id must be an integer")

    if id_ <= 0:
        raise InputError(f"Enter a positive {id_type} id")

    return id_


def text_check(text: str, acceptable_length: int|None=None):

    if (not isinstance(acceptable_length, int) or isinstance(acceptable_length, bool)) and acceptable_length is not None :
        raise OopsMyFaultError("The acceptable_length must be an integer")
    if isinstance(acceptable_length, int) and acceptable_length <= 0:
        raise OopsMyFaultError("The acceptable_length must be positive integer")

    if isinstance(text, bool):
        return InputError("Text is required")

    if not isinstance(text, (str, int, float)):
        return InputError("Text must be text or number")

    text = str(text).strip()

    if text == "":
        return InputError("Text is required")

    if acceptable_length is None:
        return text

    if len(text)  > acceptable_length:
        return InputError(f"Text must be up to {acceptable_length} characters")
    return text
