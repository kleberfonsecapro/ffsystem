from django.conf import settings
from django.utils.deprecation import MiddlewareMixin


class SecurityHeadersMiddleware(MiddlewareMixin):
    """Adiciona headers de segurança ausentes: CSP, Permissions-Policy e COOP.

    O Django já cobre X-Frame-Options (DENY), X-Content-Type-Options (nosniff)
    e Referrer-Policy via settings; aqui complementamos o que falta.
    """

    def csp(self):
        # upgrade-insecure-requests só com HTTPS de ponta a ponta: em HTTP puro
        # (dev em localhost:8000, ou sem TLS) ele quebraria todos os sub-recursos.
        csp = (
            "default-src 'self'; "
            "script-src 'self' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com; "
            "font-src 'self' https://cdnjs.cloudflare.com data:; "
            "img-src 'self' data: blob:; "
            "connect-src 'self'; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'none'"
        )
        if settings.SECURE_SSL_REDIRECT:
            csp += "; upgrade-insecure-requests"
        return csp

    def process_response(self, request, response):
        response.setdefault("Content-Security-Policy", self.csp())
        response.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=(), payment=(), usb=(), battery=(), gyroscope=()",
        )
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        return response