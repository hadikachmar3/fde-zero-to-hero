"""The problems we expect from the services outside our app. routes.py gives each one its own message."""


class SearchUnavailable(Exception):
    """Gemini didn't turn the question into numbers, so there's nothing to search with."""


class ModelUnavailable(Exception):
    """The chat model didn't answer."""
