import platform
from typing import Any, Optional, Tuple, Union
from urllib.parse import urljoin, urlparse

import click
import requests
from requests.auth import AuthBase
from requests.models import PreparedRequest, Request, Response

from valohai_cli import __version__ as VERSION
from valohai_cli.exceptions import (
    APIConnectionError,
    APIError,
    APINotFoundError,
    NotLoggedIn,
)
from valohai_cli.settings import settings
from valohai_cli.utils import force_text


class TokenAuth(AuthBase):
    def __init__(self, netloc: str, token: Optional[str]) -> None:
        super().__init__()
        self.netloc = netloc
        self.token = token

    def __call__(self, request: PreparedRequest) -> PreparedRequest:
        if (
            not request.headers.get("Authorization")
            and urlparse(request.url).netloc == self.netloc
            and self.token
        ):
            request.headers["Authorization"] = f"Token {self.token}"
        return request


class APISession(requests.Session):

    def __init__(self, base_url: str, token: Optional[str]=None, *,
        verify_ssl: Union[bool, str]=True) ->None:
        """
        :param verify_ssl: Path to a CA bundle to use,
                           or True to use the system's default CA bundle,
                           or False to disable SSL verification.
        """
        super().__init__()
        self.base_url = base_url.rstrip('/')
        self.verify = verify_ssl
        netloc = urlparse(base_url).netloc
        self.auth = TokenAuth(netloc=netloc, token=token)
        self.headers['User-Agent'] = self.get_user_agent()

    def get_user_agent(self) ->str:
        return (
            f'valohai-cli/{VERSION} '
            f'{platform.system()}/{platform.release()} '
            f'Python/{platform.python_version()}'
        )

    def prepare_request(self, request: Request) ->PreparedRequest:
        if not urlparse(request.url).netloc:
            request.url = urljoin(self.base_url + '/', request.url.lstrip('/'))
        return super().prepare_request(request)

    def request(self, method: str, url: str, **kwargs: Any) ->Response:
        try:
            response = super().request(method, url, **kwargs)
            if response.status_code == 404:
                raise APINotFoundError(response=response)
            if response.status_code >= 400:
                raise APIError(response=response)
            return response
        except requests.exceptions.RequestException as e:
            raise APIConnectionError(str(e)) from e


def _get_current_api_session() -> APISession:
    """
    Get an API session, either from the Click context cache, or a new one from the config.
    """
    host, token = get_host_and_token()
    ctx = click.get_current_context(silent=True) or None
    cache_key: str = force_text(f"_api_session_{host}_{token}")
    session: Optional[APISession] = getattr(ctx, cache_key, None) if ctx else None
    if not session:
        session = APISession(
            base_url=host,
            token=token,
            verify_ssl=settings.verify_ssl,
        )
        if ctx:
            setattr(ctx, cache_key, session)
    return session


def get_host_and_token() -> Tuple[str, str]:
    host = settings.host
    token = settings.token
    if not (host and token):
        raise NotLoggedIn("You're not logged in; try `vh login` first.")
    return (host, token)


def request(method: str, url: str, **kwargs: Any) -> Response:
    """
    Make an authenticated API request.

    See the documentation for `requests.Session.request()`.

    :param method: HTTP Method
    :param url: URL
    :param kwargs: Other kwargs, see `APISession.request()`
    :return: requests.Response
    """
    session = _get_current_api_session()
    if url.startswith(session.base_url):
        url = url[len(session.base_url) :]
    return session.request(method, url, **kwargs)
