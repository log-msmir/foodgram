from rest_framework.pagination import PageNumberPagination


class PageNumberPaginationWithLimit(PageNumberPagination):
    """Пагинатор для ограничения выборки через параметр запроса limit."""

    page_size_query_param = 'limit'
