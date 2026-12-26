# Django Query Optimization: Fixing N+1 Queries

[![tests](https://github.com/rajat4665/django-query-optimization-tricks/actions/workflows/tests.yml/badge.svg)](https://github.com/rajat4665/django-query-optimization-tricks/actions/workflows/tests.yml)

A small Django REST Framework project that shows how to find N+1 queries, fix them with `select_related`, `prefetch_related`, `Prefetch` and `annotate`, and stop them coming back with `assertNumQueries` tests.

Tested on Django 5.2 LTS and 6.1.

## Results

One page of 20 stores, 5 books per store, SQLite:

| Endpoint | Technique | Queries | Time |
|---|---|---:|---:|
| `/stores/` | None (N+1) | 122 | 19.1 ms |
| `/stores_opt_v1/` | `Prefetch` + `select_related` | **3** | 2.8 ms |
| `/stores/premium/` | Filtered `Prefetch` with `to_attr` | **3** | 2.0 ms |
| `/stores/summary/naive/` | `.count()` per store (N+1) | 22 | 4.4 ms |
| `/stores/summary/` | `annotate` | **2** | 0.9 ms |

Query counts are the same on every machine; times are not. Run `python manage.py compare_queries` to get your own.

## Quick start

Needs Python 3.10+ (3.12+ for Django 6).

```bash
git clone https://github.com/rajat4665/django-query-optimization-tricks.git
cd django-query-optimization-tricks/orm_query_tricks
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_demo
python manage.py compare_queries
python manage.py runserver
```

Open <http://127.0.0.1:8000/stores/> and check the SQL panel in Django Debug Toolbar.

## Data model

```
Publisher 1 ──── * Book * ──── * Store
          ForeignKey     ManyToMany
```

## 1. The N+1 problem

```python
queryset = Store.objects.order_by("id")
```

The serializer nests books and publishers, so Django runs 1 pagination count + 1 query for stores + 20 for books + 100 for publishers = **122 queries**.

## 2. `Prefetch` with `select_related`

```python
Store.objects.order_by("id").prefetch_related(
    Prefetch("books", queryset=Book.objects.select_related("publisher"))
)
```

- `select_related` follows a `ForeignKey` or `OneToOneField` with a SQL `JOIN`.
- `prefetch_related` loads many-to-many and reverse relations in one extra query, then matches rows in Python.

That is **3 queries**, however many books each store has.

## 3. Filter inside the prefetch

Calling `store.books.filter(...)` ignores the prefetched rows and queries again for each store. Filter in the `Prefetch` instead:

```python
Prefetch(
    "books",
    queryset=Book.objects.filter(price__gte=200).select_related("publisher"),
    to_attr="premium_books",
)
```

## 4. Aggregate in the database

If you only need a count or an average, don't load the related rows:

```python
Store.objects.annotate(
    book_count=Count("books"),
    average_price=Avg("books__price"),
)
```

Take care when you aggregate over two different to-many relations in one query: the joins multiply rows. Use `Count(..., distinct=True)` or a subquery there.

## 5. Lock it in with a test

```python
def test_optimized_list(self):
    with self.assertNumQueries(3):
        self.client.get(reverse("store_list_optimize_v1"))
```

The [test suite](orm_query_tricks/app1/tests.py) also raises the number of books per store from 5 to 25 and checks that the count stays at 3. It confirms that the slow and fast endpoints return identical data too.

```bash
python manage.py test
```

## Which one should I use?

| You need | Use |
|---|---|
| A `ForeignKey` or `OneToOneField` object | `select_related` |
| Many-to-many or reverse related objects | `prefetch_related` |
| A filtered or nested set of related objects | `Prefetch` |
| Only a count, sum or average | `annotate` |

## Author

Rajat Sharma, Senior Backend Engineer: [GitHub](https://github.com/rajat4665) · [LinkedIn](https://www.linkedin.com/in/rajat-sharma-dev/) · [Portfolio](https://rajat4665.github.io/rajat_portfolio/)
