import time
from django.core.management.base import BaseCommand
from django.test.utils import CaptureQueriesContext
from django.db import connection
from courses.models import Course


class Command(BaseCommand):
    help = "Benchmark BEFORE and AFTER optimization"

    def handle(self, *args, **options):

        c = Course.objects.first()
        if not c:
            self.stdout.write(self.style.ERROR("No course data found!"))
            return

        # ============================
        # BEFORE OPTIMIZATION
        # ============================
        self.stdout.write(self.style.WARNING("\n=== BEFORE OPTIMIZATION ==="))

        with CaptureQueriesContext(connection) as before_list:
            start = time.time()
            courses = list(Course.objects.all())

            for item in courses:
                item.instructor
                list(item.lessons.all())
                list(item.assignments.all())

            t1 = time.time() - start

        self.stdout.write(
            f"[BEFORE] Course List → {len(before_list)} queries, time={t1:.4f}s"
        )

        with CaptureQueriesContext(connection) as before_detail:
            start = time.time()
            detail = Course.objects.get(pk=c.pk)
            list(detail.lessons.all())
            list(detail.assignments.all())
            t2 = time.time() - start

        self.stdout.write(
            f"[BEFORE] Course Detail → {len(before_detail)} queries, time={t2:.4f}s"
        )

        # ============================
        # AFTER OPTIMIZATION
        # ============================
        self.stdout.write(self.style.SUCCESS("\n=== AFTER OPTIMIZATION ==="))

        with CaptureQueriesContext(connection) as after_list:
            start = time.time()
            courses2 = list(
                Course.objects.select_related("instructor").prefetch_related(
                    "lessons", "assignments"
                )
            )

            for item in courses2:
                item.instructor
                list(item.lessons.all())
                list(item.assignments.all())

            t3 = time.time() - start

        self.stdout.write(
            f"[AFTER] Course List → {len(after_list)} queries, time={t3:.4f}s"
        )

        with CaptureQueriesContext(connection) as after_detail:
            start = time.time()
            detail2 = (
                Course.objects.select_related("instructor")
                .prefetch_related("lessons", "assignments")
                .get(pk=c.pk)
            )
            list(detail2.lessons.all())
            list(detail2.assignments.all())
            t4 = time.time() - start

        self.stdout.write(
            f"[AFTER] Course Detail → {len(after_detail)} queries, time={t4:.4f}s"
        )

        self.stdout.write(self.style.SUCCESS("\nBenchmark Completed!\n"))
