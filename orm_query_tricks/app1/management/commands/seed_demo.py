from django.core.management.base import BaseCommand
from django.db import transaction

from app1.models import Book, Publisher, Store


class Command(BaseCommand):
    help = "Replace all demo data with a predictable data set, using bulk inserts."

    def add_arguments(self, parser):
        parser.add_argument("--stores", type=int, default=100)
        parser.add_argument("--books-per-store", type=int, default=5)

    @transaction.atomic
    def handle(self, *args, stores, books_per_store, **options):
        Store.objects.all().delete()
        Book.objects.all().delete()
        Publisher.objects.all().delete()

        publishers = Publisher.objects.bulk_create(
            Publisher(name=f"Publisher {i}") for i in range(1, 11)
        )
        books = Book.objects.bulk_create(
            Book(name=f"Book {i}", price=100 + i % 6 * 50, publisher=publishers[i % 10])
            for i in range(max(200, books_per_store))
        )
        store_rows = Store.objects.bulk_create(
            Store(name=f"Store {i}") for i in range(1, stores + 1)
        )
        # Writing the M2M rows in bulk avoids one store.books.add() call per store.
        through = Store.books.through
        through.objects.bulk_create(
            [
                through(
                    store_id=store.pk,
                    book_id=books[(i * books_per_store + j) % len(books)].pk,
                )
                for i, store in enumerate(store_rows)
                for j in range(books_per_store)
            ],
            batch_size=1000,
        )
        self.stdout.write(
            self.style.SUCCESS(f"Seeded {stores} stores with {books_per_store} books each")
        )
