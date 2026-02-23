from django.db import models


class Project(models.Model):
    project_id = models.CharField(max_length=20, unique=True)
    project_name = models.CharField(max_length=255)
    project_type = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=100, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    project_status = models.CharField(max_length=50, blank=True)
    priority = models.CharField(max_length=50, blank=True)
    budget = models.FloatField(default=0)
    actual_cost = models.FloatField(default=0)
    progress = models.FloatField(default=0)

    def __str__(self):
        return f"{self.project_name} ({self.project_id})"


class Task(models.Model):
    task_id = models.CharField(max_length=20)  # remove unique=True
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="tasks")
    task_name = models.CharField(max_length=255)
    task_status = models.CharField(max_length=50, blank=True)
    assigned_to = models.CharField(max_length=100, blank=True)
    hours_spent = models.FloatField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["project", "task_id"], name="unique_task_per_project")
        ]

    def __str__(self):
        return f"{self.project.project_id} - {self.task_id}: {self.task_name}"


class Risk(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="risks")
    title = models.CharField(max_length=255)
    severity = models.CharField(max_length=20, default="medium")
    status = models.CharField(max_length=50, default="open")
    mitigation_plan = models.TextField(blank=True)

    def __str__(self):
        return f"{self.title} ({self.severity})"
