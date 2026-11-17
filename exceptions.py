class URLCheckError(Exception):
    pass

class DatabaseError(Exception):
    pass

class NotFound(Exception):
    pass

class InputError(Exception):
    pass

class NonExistentURLError(Exception):
    pass

class SecurityError(Exception):
    pass

class UnavailableURLError(Exception):
    pass

class OopsMyFaultError(Exception):
    """Raises when a function is called improperly by the code. It's the developer's wrong input and not the user's."""
