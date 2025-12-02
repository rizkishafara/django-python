from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.utils import timezone

from courses.models import Course, Lesson, Assignment, Student, Submission, Profile


class Command(BaseCommand):
    help = "Seed sample data (instructor, students, course, lessons, assignments, submissions) idempotently."

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("Starting sample data seeding..."))

        # Instructor
        instructor, created = User.objects.get_or_create(
            username="instructor1",
            defaults={
                "email": "instructor1@example.com",
                "first_name": "Instructor",
                "last_name": "One",
            },
        )
        if created:
            instructor.set_password("password123")
            instructor.save()
        Profile.objects.get_or_create(
            user=instructor, defaults={"bio": "Pengajar utama platform."}
        )

        # Course
        course, _ = Course.objects.get_or_create(
            title="Dasar Pemrograman Python",
            defaults={
                "description": "Course pengantar Python dengan contoh praktis.",
                "instructor": instructor,
            },
        )

        # Lessons
        lessons_data = [
            ("Pendahuluan Python", "Apa itu Python dan mengapa populer."),
            (
                "Tipe Data & Variabel",
                "Menjelaskan tipe data dasar dan cara pakai variabel.",
            ),
            ("Kontrol Alur", "If, for, while, dan contoh penggunaan."),
        ]
        for title, content in lessons_data:
            Lesson.objects.get_or_create(
                course=course, title=title, defaults={"content": content}
            )

        # Assignments
        deadlines = [
            timezone.now() + timezone.timedelta(days=7),
            timezone.now() + timezone.timedelta(days=14),
        ]
        assignments_data = [
            ("Tugas 1 - Basic Syntax", deadlines[0]),
            ("Tugas 2 - Looping", deadlines[1]),
        ]
        assignment_objs = []
        for title, deadline in assignments_data:
            assignment, _ = Assignment.objects.get_or_create(
                course=course, title=title, defaults={"deadline": deadline}
            )
            assignment_objs.append(assignment)

        # Students
        student_specs = [
            ("student1", "student1@example.com"),
            ("student2", "student2@example.com"),
        ]
        student_objs = []
        for username, email in student_specs:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": email,
                    "first_name": username.capitalize(),
                    "last_name": "User",
                },
            )
            if created:
                user.set_password("password123")
                user.save()
            Profile.objects.get_or_create(
                user=user, defaults={"bio": f"Bio untuk {username}."}
            )
            student, _ = Student.objects.get_or_create(user=user)
            student.courses.add(course)
            student_objs.append(student)

        # Submissions (dummy text files) - only if not exists
        for assignment in assignment_objs:
            for student in student_objs:
                sub_exists = Submission.objects.filter(
                    assignment=assignment, student=student
                ).exists()
                if not sub_exists:
                    content = ContentFile(
                        f"Jawaban {student.user.username} untuk {assignment.title}\n"
                    )
                    submission = Submission(assignment=assignment, student=student)
                    submission.file.save(
                        f"{assignment.title.replace(' ', '_')}_{student.user.username}.txt",
                        content,
                        save=True,
                    )
                    submission.grade = None  # belum dinilai
                    submission.save()

        self.stdout.write(self.style.SUCCESS("Sample data seeding complete."))
