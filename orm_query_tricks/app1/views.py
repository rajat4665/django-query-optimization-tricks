from django.db.models import Avg, Count, Prefetch
from rest_framework import generics

from .models import Book, Store
from .serializers import (
    NaiveStoreSummarySerializer,
    PremiumStoreSerializer,
    StoreSerializer,
    StoreSummarySerializer,
)

PREMIUM_PRICE = 200


class StoreList(generics.ListAPIView):
    """N+1 on purpose: one query per store, then one per book."""

    queryset = Store.objects.order_by("id")
    serializer_class = StoreSerializer


class OptimizedStoreList(generics.ListAPIView):
    """Same response as StoreList, with a fixed number of queries."""

    queryset = Store.objects.order_by("id").prefetch_related(
        Prefetch("books", queryset=Book.objects.select_related("publisher"))
    )
    serializer_class = StoreSerializer


class PremiumStoreList(generics.ListAPIView):
    """Filter related rows in the prefetch, not with .filter() per store."""

    queryset = Store.objects.order_by("id").prefetch_related(
        Prefetch(
            "books",
            queryset=Book.objects.filter(price__gte=PREMIUM_PRICE).select_related("publisher"),
            to_attr="premium_books",
        )
    )
    serializer_class = PremiumStoreSerializer


class NaiveStoreSummaryList(generics.ListAPIView):
    """N+1 on purpose: .count() runs once per store."""

    queryset = Store.objects.order_by("id")
    serializer_class = NaiveStoreSummarySerializer


class StoreSummaryList(generics.ListAPIView):
    """Let the database aggregate instead of loading or counting per store."""

    queryset = Store.objects.annotate(
        book_count=Count("books"), average_price=Avg("books__price")
    ).order_by("id")
    serializer_class = StoreSummarySerializer
