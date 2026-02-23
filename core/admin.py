try:
	from django.contrib import admin
except Exception:
	# Fallback stub for editor/linter environments without Django installed
	class _DummySite:
		def register(self, *args, **kwargs):
			return None
	class _DummyAdmin:
		site = _DummySite()
	admin = _DummyAdmin()

from .models import Project, Task, Risk

admin.site.register(Project)
admin.site.register(Task)
admin.site.register(Risk)
