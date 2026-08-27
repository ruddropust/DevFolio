from rest_framework.throttling import AnonRateThrottle, SimpleRateThrottle


class AnonymousGlobalThrottle(AnonRateThrottle):
    scope = "anon_global"


class IPScopedThrottle(SimpleRateThrottle):
    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class CommentThrottle(IPScopedThrottle):
    scope = "comment"


class ContactThrottle(IPScopedThrottle):
    scope = "contact"


class LikeThrottle(SimpleRateThrottle):
    scope = "like"

    def get_cache_key(self, request, view):
        ident = request.headers.get("X-Visitor-Id") or self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}
