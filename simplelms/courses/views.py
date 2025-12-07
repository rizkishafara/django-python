from django.shortcuts import render
from django.core.cache import cache
from django.views.decorators.cache import cache_page
from django.db.models import Count

from .models import Course, Lesson, Student, Assignment, Submission, Profile


# Create your views here.
@cache_page(60 * 15)  # cache halaman selama 15 menit
def popular_courses(request):
    courses = Course.objects.order_by("-created_at")[:10]
    return render(request, "courses/popular_courses.html", {"courses": courses})


def course_list(request):

    courses = Course.objects.prefetch_related("lessons", "assignments")
    courses = Course.objects.select_related("instructor").annotate(
        total_lessons=Count("lessons")
    )

    return render(request, "courses/course_list.html", {"courses": courses})


def course_detail(request, pk):
    course = (
        Course.objects.select_related("instructor")
        .prefetch_related("lessons", "assignments")
        .get(pk=pk)
    )
    lessons = course.lessons.all()
    assignments = course.assignments.all()
    context = {
        "course": course,
        "lessons": lessons,
        "assignments": assignments,
    }

    return render(request, "courses/course_detail.html", context)


def assignment_detail(request, pk):
    assignment = (
        Assignment.objects.select_related("course")
        .prefetch_related("submissions__student")
        .get(pk=pk)
    )
    submissions = assignment.submissions.all()
    context = {
        "assignment": assignment,
        "submissions": submissions,
    }
    return render(request, "courses/assignment_detail.html", context)


# contoh penggunaan caching dengan redis
def course_dashboard(request):
    cache_key = "dashboard_courses"
    courses = cache.get(cache_key)
    if courses is None:
        courses = list(
            Course.objects.select_related("instructor").order_by("-created_at")[:5]
        )
        cache.set(cache_key, courses, timeout=300)  # cache 5 menit
    return render(request, "courses/dashboard.html", {"courses": courses})
