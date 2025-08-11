# proxy_manager.py
from aiohttp import ClientSession
from aiohttp_socks import ProxyConnector

async def create_session_with_proxy(proxy_url: str = None):
    if not proxy_url:
        return ClientSession()
    try:
        connector = ProxyConnector.from_url(proxy_url)
        return ClientSession(connector=connector)
    except:
        return ClientSession()