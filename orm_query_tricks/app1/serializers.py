from rest_framework import serializers

from .models import Book, Publisher, Store


class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        fields = ["id", "name"]


class BookSerializer(serializers.ModelSerializer):
    publisher = PublisherSerializer(read_only=True)

    class Meta:
        model = Book
        fields = ["id", "name", "price", "publisher"]


class StoreSerializer(serializers.ModelSerializer):
    books = BookSerializer(many=True, read_only=True)

    class Meta:
        model = Store
        fields = ["id", "name", "books"]


class PremiumStoreSerializer(serializers.ModelSerializer):
    # Reads the list that Prefetch(to_attr="premium_books") put on each store.
    premium_books = BookSerializer(many=True, read_only=True)

    class Meta:
        model = Store
        fields = ["id", "name", "premium_books"]


class NaiveStoreSummarySerializer(serializers.ModelSerializer):
    book_count = serializers.SerializerMethodField()

    class Meta:
        model = Store
        fields = ["id", "name", "book_count"]

    def get_book_count(self, store):
        return store.books.count()  # one extra query per store


class StoreSummarySerializer(serializers.ModelSerializer):
    book_count = serializers.IntegerField(read_only=True)
    average_price = serializers.FloatField(read_only=True)

    class Meta:
        model = Store
        fields = ["id", "name", "book_count", "average_price"]
