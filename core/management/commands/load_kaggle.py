import pandas as pd
from django.core.management.base import BaseCommand
from core.models import Project, Task


class Command(BaseCommand):
    help = "Load cleaned Kaggle dataset into the database"

    def handle(self, *args, **options):
        path = "data/clean/cleaned_project_management.csv"
        df = pd.read_csv(path)

        created_projects = 0
        created_tasks = 0

        for _, row in df.iterrows():
            # Create/Update Project
            project, p_created = Project.objects.update_or_create(
                project_id=str(row["project_id"]).strip(),
                defaults={
                    "project_name": str(row.get("project_name", "")),
                    "project_type": str(row.get("project_type", "")),
                    "location": str(row.get("location", "")),
                    "project_status": str(row.get("project_status", "")),
                    "priority": str(row.get("priority", "")),
                    "budget": float(row.get("budget", 0) or 0),
                    "actual_cost": float(row.get("actual_cost", 0) or 0),
                    "progress": float(row.get("progress", 0) or 0),
                },
            )
            if p_created:
                created_projects += 1

            # Create/Update Task (if task_id exists)
            if "task_id" in df.columns and pd.notna(row.get("task_id")):
                raw_task_id = str(row["task_id"]).strip()
                task, t_created = Task.objects.update_or_create(
                    project=project,
                    task_id=raw_task_id,
                    defaults={
                        "task_name": str(row.get("task_name", "")),
                        "task_status": str(row.get("task_status", "")),
                        "assigned_to": str(row.get("assigned_to", "")),
                        "hours_spent": float(row.get("hours_spent", 0) or 0),
                    },
                )

                if t_created:
                    created_tasks += 1

        self.stdout.write(self.style.SUCCESS(
            f"✅ Import complete. New Projects: {created_projects}, New Tasks: {created_tasks}"
        ))
