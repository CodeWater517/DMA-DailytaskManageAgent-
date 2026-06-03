from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


class AuthApiTests(APITestCase):
    def test_register_login_and_me_use_compatible_response_shape(self):
        register_response = self.client.post(
            "/api/v1/auth/register",
            {
                "email": "Ada@Example.com",
                "password": "secret123",
                "displayName": "Ada",
            },
            format="json",
        )

        self.assertEqual(register_response.status_code, 200)
        self.assertTrue(register_response.data["success"])
        self.assertEqual(register_response.data["message"], "ok")
        self.assertIn("timestamp", register_response.data)
        self.assertIn("token", register_response.data["data"])
        self.assertEqual(register_response.data["data"]["user"]["email"], "ada@example.com")
        self.assertEqual(register_response.data["data"]["user"]["displayName"], "Ada")

        login_response = self.client.post(
            "/api/v1/auth/login",
            {"email": "ada@example.com", "password": "secret123"},
            format="json",
        )

        self.assertEqual(login_response.status_code, 200)
        token = login_response.data["data"]["token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        me_response = self.client.get("/api/v1/auth/me")

        self.assertEqual(me_response.status_code, 200)
        self.assertEqual(me_response.data["data"]["displayName"], "Ada")

    def test_register_rejects_duplicate_email(self):
        User = get_user_model()
        User.objects.create_user(email="ada@example.com", password="secret123", display_name="Ada")

        response = self.client.post(
            "/api/v1/auth/register",
            {
                "email": "ADA@example.com",
                "password": "secret123",
                "displayName": "Another Ada",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data["success"])
