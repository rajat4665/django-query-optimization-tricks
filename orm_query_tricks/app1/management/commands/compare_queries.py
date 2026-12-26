from time import perf_counter

from django.core.management.base import BaseCommand
from django.db import connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIRequestFactory

from app1 import views

ENDPOINTS = [
    ("/stores/", views.StoreList),
    ("/stores_opt_v1/", views.OptimizedStoreList),
    ("/stores/premium/", views.PremiumStoreList),
    ("/stores/summary/naive/", views.NaiveStoreSummaryList),
    ("/stores/summary/", views.StoreSummaryList),
]


class Command(BaseCommand):
    help = "Print the query count and response time of each endpoint."

    def handle(self, *args, **options):
        factory = APIRequestFactory()
        self.stdout.write(f"{'endpoint':<26}{'queries':>8}{'best of 5':>12}")
        for path, view in ENDPOINTS:
            handler = view.as_view()
            timings = []
            for _ in range(5):
                with CaptureQueriesContext(connection) as captured:
                    start = perf_counter()
                    handler(factory.get(path, SERVER_NAME="localhost")).render()
                    timings.append((perf_counter() - start) * 1000)
            self.stdout.write(f"{path:<26}{len(captured):>8}{min(timings):>9.1f} ms")
