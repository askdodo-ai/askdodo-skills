"""Bounded public HTTPS reads for repository maintenance tools; no credentials."""
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

APPROVED_HOSTS = frozenset({'askdodo.com', 'gateway.askdodo.com', 'developers.openai.com', 'code.claude.com', 'cursor.com', 'github.com', 'agent-plugins.org', 'docs.github.com', 'docs.grok.com', 'learn.chatgpt.com', 'openrouter.ai', 'api.venice.ai', 'docs.venice.ai'})


def approved(url):
    value = urlsplit(url)
    return value.scheme == 'https' and value.hostname in APPROVED_HOSTS and not value.username and not value.password and value.port in (None, 443)


class PublicRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not approved(newurl):
            raise ValueError('Redirect outside reviewed public HTTPS hosts')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_public(url, timeout=30):
    if not approved(url):
        raise ValueError('URL outside reviewed public HTTPS hosts')
    request = Request(url, headers={'Accept': 'application/json,text/html', 'User-Agent': 'askdodo-skills-maintenance/0.1'})
    return build_opener(PublicRedirects()).open(request, timeout=timeout)
