import logging

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_access_token: str | None = None
_access_token_expire_at: float = 0


async def code2session(code: str) -> dict:
    """Exchange wx.login code for openid. In dev without credentials, fake openid."""
    if not settings.wechat_app_id or not settings.wechat_app_secret:
        if settings.allow_dev_login:
            return {"openid": f"dev_{code}", "session_key": "dev"}
        raise RuntimeError("WeChat credentials not configured")

    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.wechat_app_id,
        "secret": settings.wechat_app_secret,
        "js_code": code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params)
        data = resp.json()
    if "openid" not in data:
        raise RuntimeError(data.get("errmsg", "code2session failed"))
    return data


async def get_access_token() -> str | None:
    global _access_token, _access_token_expire_at
    import time

    if not settings.wechat_app_id or not settings.wechat_app_secret:
        return None
    now = time.time()
    if _access_token and now < _access_token_expire_at - 60:
        return _access_token

    url = "https://api.weixin.qq.com/cgi-bin/token"
    params = {
        "grant_type": "client_credential",
        "appid": settings.wechat_app_id,
        "secret": settings.wechat_app_secret,
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params)
        data = resp.json()
    token = data.get("access_token")
    if not token:
        logger.warning("Failed to get WeChat access_token: %s", data)
        return None
    _access_token = token
    _access_token_expire_at = now + int(data.get("expires_in", 7200))
    return token


async def send_subscribe_message(
    openid: str,
    template_id: str,
    page: str,
    data: dict,
) -> bool:
    token = await get_access_token()
    if not token:
        logger.info("Skip subscribe message (no token): to=%s", openid)
        return False
    url = f"https://api.weixin.qq.com/cgi-bin/message/subscribe/send?access_token={token}"
    payload = {
        "touser": openid,
        "template_id": template_id,
        "page": page,
        "data": data,
        "miniprogram_state": "developer",
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(url, json=payload)
        result = resp.json()
    ok = result.get("errcode", -1) == 0
    if not ok:
        logger.warning("Subscribe message failed: %s", result)
    return ok
