"""Ask for a password before anybody uses the app online."""

from secrets import compare_digest
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.config import get_settings

# * The browser shows its own login window for this. auto_error=False: we decide below.
login_window = HTTPBasic(auto_error=False)


# * Added in 08.03: runs before every endpoint.
def check_password(login: Annotated[HTTPBasicCredentials | None, Depends(login_window)]) -> None:
    password = get_settings().app_password
    if password is None:
        return  # No APP_PASSWORD, for example on your laptop: the app stays open.

    # * compare_digest is the safe way to compare two secrets.
    if login is None or not compare_digest(login.password, password.get_secret_value()):
        raise HTTPException(401, detail="Wrong password.", headers={"WWW-Authenticate": "Basic"})
