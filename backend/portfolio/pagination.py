from rest_framework.pagination import PageNumberPagination


class DefaultPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50


class PostsPagination(DefaultPagination):
    page_size = 6


class ProjectsPagination(DefaultPagination):
    page_size = 9


class CommentsPagination(DefaultPagination):
    page_size = 10
