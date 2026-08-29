import re

from django.http import HttpResponseRedirect

MOBILE = "mobile"
DESKTOP = "desktop"

# Detecta aparelhos realmente móveis (telas pequenas/touch compacto).
# A ausência de "android"/"ipad" proposital evita classificar tablets como
# mobile e permite que "Request Desktop Site" no Android volte ao desktop.
_MOBILE_UA_RE = re.compile(
    r"(?i)(iphone|ipod|webos|blackberry|opera mini|iemobile|windows phone|\bmobile\b)"
)


def is_mobile_user_agent(user_agent):
    return bool(_MOBILE_UA_RE.search(user_agent or ""))


class DeviceMiddleware:
    """Torna o device acessível como request.device/request.is_mobile.

    - Aceita override explícito via ?view=mobile|desktop, gravando em sessão
      e redirecionando para a URL limpa (evita o parâmetro se repetir).
    - Sem override, usa o User-Agent.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    @staticmethod
    def _clean_url(request):
        qs = request.GET.copy()
        qs.pop("view", None)
        url = request.path
        if qs:
            url += "?" + qs.urlencode()
        return url

    def __call__(self, request):
        forced = request.GET.get("view")
        if forced in (MOBILE, DESKTOP):
            request.session["device_view"] = forced
            return HttpResponseRedirect(self._clean_url(request))

        device = request.session.get("device_view", "")
        if device not in (MOBILE, DESKTOP):
            device = (
                MOBILE
                if is_mobile_user_agent(request.META.get("HTTP_USER_AGENT", ""))
                else DESKTOP
            )

        request.device = device
        request.is_mobile = device == MOBILE
        return self.get_response(request)