# TODO There's certainly more than one way to do this task, so take your pick.
from rest_framework import serializers
from .models import Post, Comment


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'text', 'timestamp', 'username']


class PostSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    comment_count = serializers.IntegerField(source='comments.count', read_only=True)
    comments = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ['id', 'text', 'timestamp', 'username', 'comment_count', 'comments']

    def get_comments(self, obj):
        # Latest 3 comments for each post
        qs = obj.comments.order_by('-timestamp')[:3]

        # For RANDOM comments instead of latest:
        # qs = obj.comments.order_by('?')[:3]

        return CommentSerializer(qs, many=True).data
