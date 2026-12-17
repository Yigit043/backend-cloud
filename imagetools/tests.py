import base64
import io

from django.test import SimpleTestCase
from PIL import Image


def png_base64(width: int, height: int, color=(200, 40, 120)) -> str:
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), color).save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


class ResolutionTests(SimpleTestCase):
    def test_resolution_of_base64_image(self):
        response = self.client.post(
            "/get/resolution", {"image": png_base64(40, 30)}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["width"], 40)
        self.assertEqual(response.json()["height"], 30)

    def test_resolution_of_uploaded_file(self):
        data = io.BytesIO(base64.b64decode(png_base64(64, 48)))
        data.name = "test.png"
        response = self.client.post("/get/resolution", {"image": data})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["width"], 64)

    def test_invalid_image_returns_400(self):
        response = self.client.post(
            "/get/resolution", {"image": "not-an-image"}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get("/get/resolution").status_code, 405)

    def test_version_endpoint(self):
        response = self.client.get("/version")
        self.assertEqual(response.status_code, 200)
        self.assertIn("version", response.json())


class GrayscaleTests(SimpleTestCase):
    def test_grayscale_returns_gray_png_of_same_size(self):
        response = self.client.post(
            "/convert/grayscale", {"image": png_base64(32, 16)}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual((data["width"], data["height"]), (32, 16))
        gray = Image.open(io.BytesIO(base64.b64decode(data["image"])))
        self.assertEqual(gray.mode, "L")
        self.assertEqual(gray.size, (32, 16))

    def test_grayscale_value_of_a_colored_pixel(self):
        response = self.client.post(
            "/convert/grayscale",
            {"image": png_base64(4, 4, color=(255, 0, 0))},
            content_type="application/json",
        )
        gray = Image.open(io.BytesIO(base64.b64decode(response.json()["image"])))
        self.assertEqual(gray.getpixel((0, 0)), 76)  # 0.299 * 255

    def test_invalid_image_returns_400(self):
        response = self.client.post(
            "/convert/grayscale", {"image": "???"}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
