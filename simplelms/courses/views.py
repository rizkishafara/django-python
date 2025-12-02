from django.shortcuts import render
from .models import Course, Lesson, Student, Assignment, Submission, Profile

# Create your views here.


def course_list(request):
    courses = Course.objects.all()
    return render(request, "courses/course_list.html", {"courses": courses})


def course_detail(request, pk):
    course = Course.objects.get(id=pk)
    lessons = course.lessons.all()
    assignments = course.assignments.all()
    context = {
        "course": course,
        "lessons": lessons,
        "assignments": assignments,
    }

    return render(request, "courses/course_detail.html", context)


def assignment_detail(request, pk):
    assignment = Assignment.objects.get(id=pk)
    submissions = assignment.submissions.all()
    context = {
        "assignment": assignment,
        "submissions": submissions,
    }
    return render(request, "courses/assignment_detail.html", context)
