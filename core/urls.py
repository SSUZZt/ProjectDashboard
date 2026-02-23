from django.urls import path
from .views import dashboard, projects_list, tasks_list, risks_list

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("projects/", projects_list, name="projects_list"),
    path("tasks/", tasks_list, name="tasks_list"),
    path("risks/", risks_list, name="risks_list"),
]