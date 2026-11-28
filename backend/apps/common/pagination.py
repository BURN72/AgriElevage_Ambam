"""Pagination de l'API : 20 éléments par page par défaut (docs/03-architecture.md)."""

from rest_framework.pagination import PageNumberPagination


class DefaultPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
