from debug_toolbar.toolbar import debug_toolbar_urls
from django.contrib import admin
from django.urls import include, path

from app1 import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api-auth/", include("rest_framework.urls")),
    path("stores/", views.StoreList.as_view(), name="store_list"),
    path("stores_opt_v1/", views.OptimizedStoreList.as_view(), name="store_list_optimize_v1"),
    path("stores/premium/", views.PremiumStoreList.as_view(), name="store_premium"),
    path("stores/summary/naive/", views.NaiveStoreSummaryList.as_view(), name="store_summary_naive"),
    path("stores/summary/", views.StoreSummaryList.as_view(), name="store_summary"),
] + debug_toolbar_urls()
