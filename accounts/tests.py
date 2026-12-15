
from django.contrib.auth import get_user_model
from django.test import TestCase


User = get_user_model()


class UserModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="test_user",
            email="test@example.com",
            password="TestPassword123!",
        )

    def test_user_is_created(self):
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(self.user.username, "test_user")

    def test_user_string_representation(self):
        self.assertEqual(str(self.user), "test_user")

    def test_user_authentication(self):
        result = self.client.login(
            username="test_user",
            password="TestPassword123!",
        )
        self.assertTrue(result)
