from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

PAGE_SIZE = 20
BOOKS_PER_STORE = 5


class QueryCountTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.seed(BOOKS_PER_STORE)

    @staticmethod
    def seed(books_per_store):
        call_command(
            "seed_demo", stores=40, books_per_store=books_per_store, stdout=StringIO()
        )

    def assert_queries(self, name, expected):
        with self.assertNumQueries(expected):
            response = self.client.get(reverse(name))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["results"]), PAGE_SIZE)
        return response.json()

    def test_naive_list_has_n_plus_one(self):
        # COUNT + stores + books per store + publisher per book
        self.assert_queries("store_list", 2 + PAGE_SIZE + PAGE_SIZE * BOOKS_PER_STORE)

    def test_optimized_list(self):
        self.assert_queries("store_list_optimize_v1", 3)

    def test_optimized_count_does_not_grow_with_data(self):
        self.seed(books_per_store=25)
        self.assert_queries("store_list_optimize_v1", 3)

    def test_both_lists_return_the_same_data(self):
        self.assertEqual(
            self.client.get(reverse("store_list")).json()["results"],
            self.client.get(reverse("store_list_optimize_v1")).json()["results"],
        )

    def test_premium_list_filters_in_the_prefetch(self):
        data = self.assert_queries("store_premium", 3)
        prices = [b["price"] for s in data["results"] for b in s["premium_books"]]
        self.assertTrue(prices)
        self.assertTrue(all(price >= 200 for price in prices))

    def test_naive_summary_has_n_plus_one(self):
        self.assert_queries("store_summary_naive", 2 + PAGE_SIZE)

    def test_annotated_summary(self):
        data = self.assert_queries("store_summary", 2)
        self.assertEqual(data["results"][0]["book_count"], BOOKS_PER_STORE)
        self.assertEqual(data["results"][0]["average_price"], 200.0)
