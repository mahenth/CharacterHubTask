from rest_framework.pagination import CursorPagination


class PostCursorPagination(CursorPagination):
    page_size = 10          # number of posts per page
    ordering = '-timestamp' # newest posts first
