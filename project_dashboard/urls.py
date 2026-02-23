try:
    from django.contrib import admin
    from django.urls import path, include
    from django.contrib.auth import views as auth_views
except Exception:
    # Stubs for environments without Django (for linters/tests)
    class _AdminStub:
        class _Site:
            urls = []
        site = _Site()
    admin = _AdminStub()

    def path(route, view, name=None):
        return (route, view, name)

    def include(arg):
        return arg

    class _AuthViews:
        class LoginView:
            @staticmethod
            def as_view(template_name=None):
                def view(request):  # pragma: no cover
                    raise NotImplementedError("Django not available")
                return view
        class LogoutView:
            @staticmethod
            def as_view():
                def view(request):  # pragma: no cover
                    raise NotImplementedError("Django not available")
                return view
    auth_views = _AuthViews()

urlpatterns = [
    path("admin/", admin.site.urls),

    path("login/", auth_views.LoginView.as_view(template_name="core/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("", include("core.urls")),
]
