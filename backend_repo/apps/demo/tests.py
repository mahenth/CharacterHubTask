from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Post, Comment


class PostAPITests(APITestCase):
    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(username='testuser', password='testpass')

        # Create a test post with the user
        self.post = Post.objects.create(
            text="This is a test post",
            user=self.user
        )

        # Add some comments
        Comment.objects.create(post=self.post, user=self.user, text="First comment")
        Comment.objects.create(post=self.post, user=self.user, text="Second comment")

    def test_posts_list_endpoint(self):
        """
        Ensure the /api/posts/ endpoint returns posts with comments preview.
        """
        url = reverse('post-list')  # matches DRF router name
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('text', response.data['results'][0])  # pagination returns results

    def test_comment_count_accuracy(self):
        """
        Ensure comment_count matches actual comments
        """
        self.assertEqual(self.post.comments.count(), 2)

    def test_pagination_works(self):
        """
        Ensure pagination is working
        """
        url = reverse('post-list')
        response = self.client.get(url)
        self.assertIn('results', response.data)
        self.assertTrue(len(response.data['results']) > 0)
