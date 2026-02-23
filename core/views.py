import json
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg, F, Value
from django.db.models.functions import Coalesce
from django.shortcuts import render
from django.utils import timezone

from .models import Project, Task, Risk


@login_required
def dashboard(request):
    # -----------------------
    # 1) Filter values (from DB)
    # -----------------------
    status_options = list(
        Project.objects.exclude(project_status__isnull=True)
        .exclude(project_status__exact="")
        .values_list("project_status", flat=True).distinct().order_by("project_status")
    )
    priority_options = list(
        Project.objects.exclude(priority__isnull=True)
        .exclude(priority__exact="")
        .values_list("priority", flat=True).distinct().order_by("priority")
    )
    location_options = list(
        Project.objects.exclude(location__isnull=True)
        .exclude(location__exact="")
        .values_list("location", flat=True).distinct().order_by("location")
    )

    # Selected filters from URL (?status=...&priority=...&location=...)
    selected_status = request.GET.get("status", "").strip()
    selected_priority = request.GET.get("priority", "").strip()
    selected_location = request.GET.get("location", "").strip()

    # -----------------------
    # 2) Filtered queryset
    # -----------------------
    projects_qs = Project.objects.all()
    if selected_status:
        projects_qs = projects_qs.filter(project_status=selected_status)
    if selected_priority:
        projects_qs = projects_qs.filter(priority=selected_priority)
    if selected_location:
        projects_qs = projects_qs.filter(location=selected_location)

    # Tasks and risks filtered by the same project filters
    tasks_qs = Task.objects.filter(project__in=projects_qs)
    risks_qs = Risk.objects.filter(project__in=projects_qs)

    # -----------------------
    # 3) KPIs (filtered)
    # -----------------------
    total_projects = projects_qs.count()
    total_tasks = tasks_qs.count()
    total_risks = risks_qs.count()

    completed_tasks = tasks_qs.filter(task_status="Completed").count()
    in_progress_tasks = tasks_qs.filter(task_status="In Progress").count()
    not_started_tasks = tasks_qs.filter(task_status="Not Started").count()

    today = timezone.now().date()
    overdue_projects = projects_qs.filter(end_date__isnull=False, end_date__lt=today).count()

    over_budget = projects_qs.filter(actual_cost__gt=F("budget")).count()

    avg_progress = projects_qs.aggregate(avg=Avg("progress"))["avg"] or 0

    # -----------------------
    # 4) Charts (filtered)
    # -----------------------
    proj_status_qs = (
        projects_qs.values("project_status")
        .annotate(count=Count("id"))
        .order_by("project_status")
    )
    project_status_labels = [row["project_status"] or "Unknown" for row in proj_status_qs]
    project_status_counts = [row["count"] for row in proj_status_qs]

    task_status_labels = ["Completed", "In Progress", "Not Started"]
    task_status_counts = [completed_tasks, in_progress_tasks, not_started_tasks]

    # Risks by severity (works even if you add risks later)
    risk_sev_qs = (
        risks_qs.values("severity")
        .annotate(count=Count("id"))
        .order_by("severity")
    )
    risk_severity_labels = [row["severity"] or "unknown" for row in risk_sev_qs]
    risk_severity_counts = [row["count"] for row in risk_sev_qs]

    # -----------------------
    # 5) Top 10 over-budget projects (filtered)
    # -----------------------
    top_over_budget = (
        projects_qs.annotate(
            budget_safe=Coalesce(F("budget"), Value(0.0)),
            cost_safe=Coalesce(F("actual_cost"), Value(0.0)),
            overrun=F("cost_safe") - F("budget_safe"),
        )
        .filter(overrun__gt=0)
        .order_by("-overrun")[:10]
    )

    context = {
        # dropdown options + selected filters
        "status_options": status_options,
        "priority_options": priority_options,
        "location_options": location_options,
        "selected_status": selected_status,
        "selected_priority": selected_priority,
        "selected_location": selected_location,

        # KPIs
        "total_projects": total_projects,
        "total_tasks": total_tasks,
        "total_risks": total_risks,
        "completed_tasks": completed_tasks,
        "in_progress_tasks": in_progress_tasks,
        "not_started_tasks": not_started_tasks,
        "over_budget": over_budget,
        "overdue_projects": overdue_projects,
        "avg_progress": round(float(avg_progress), 2),

        # charts (JSON strings)
        "project_status_labels": json.dumps(project_status_labels),
        "project_status_counts": json.dumps(project_status_counts),
        "task_status_labels": json.dumps(task_status_labels),
        "task_status_counts": json.dumps(task_status_counts),
        "risk_severity_labels": json.dumps(risk_severity_labels),
        "risk_severity_counts": json.dumps(risk_severity_counts),

        # tables
        "top_over_budget": top_over_budget,
    }
    return render(request, "core/dashboard.html", context)


@login_required
def projects_list(request):
    projects = Project.objects.all().order_by("project_id")
    return render(request, "core/projects_list.html", {"projects": projects})


@login_required
def tasks_list(request):
    tasks = Task.objects.select_related("project").all().order_by("project__project_id", "task_id")
    return render(request, "core/tasks_list.html", {"tasks": tasks})


@login_required
def risks_list(request):
    risks = Risk.objects.select_related("project").all().order_by("-id")
    return render(request, "core/risks_list.html", {"risks": risks})