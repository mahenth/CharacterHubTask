# TODO There's certainly more than one way to do this task, so take your pick.
from rest_framework import viewsets, mixins
from .models import Post
from .serializers import PostSerializer
from .pagination import PostCursorPagination


class PostViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    API endpoint for listing posts with their latest 3 comments.
    Supports infinite scrolling via cursor pagination.
    """
    queryset = (
        Post.objects
        .select_related('user')
        .prefetch_related('comments__user')
        .all()
    )
    serializer_class = PostSerializer
    pagination_class = PostCursorPagination
