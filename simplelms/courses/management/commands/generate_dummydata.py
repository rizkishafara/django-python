from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from courses.models import Course, Lesson, Assignment, Student
from django.utils import timezone
from datetime import timedelta
import random


class Command(BaseCommand):
    help = "Generate large dummy dataset for benchmarking"

    def handle(self, *args, **options):

        self.stdout.write(self.style.WARNING("Creating instructor & students..."))
        instructor, _ = User.objects.get_or_create(username="instructor_dummy")

        # create 50 students
        students = []
        for i in range(50):
            user, _ = User.objects.get_or_create(username=f"student_{i}")
            student, _ = Student.objects.get_or_create(user=user)
            students.append(student)

        self.stdout.write(
            self.style.WARNING("Generating Courses, Lessons, Assignments...")
        )

        for i in range(1000):  # 1000 courses
            c = Course.objects.create(
                title=f"Course {i}",
                description="Dummy description",
                instructor=instructor,
            )

            # 5 assignments per course (≈ 5000)
            for a in range(5):
                Assignment.objects.create(
                    course=c,
                    title=f"Assignment {i}-{a}",
                    deadline=timezone.now() + timedelta(days=random.randint(1, 30)),
                )

            # 5 lessons per course (≈ 5000)
            for l in range(5):
                Lesson.objects.create(
                    course=c, title=f"Lesson {i}-{l}", content="Lorem ipsum"
                )

            # connect students (random)
            for s in random.sample(students, 10):  # 10 students per course
                s.courses.add(c)

        self.stdout.write(self.style.SUCCESS("Dummy data successfully created!"))
