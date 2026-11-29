import io
from unittest.mock import patch

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image

from apps.accounts.tests.factories import UserFactory
from apps.catalog.models import ProductImage

from .factories import ApprovedSellerProfileFactory, ProductFactory, ProductImageFactory

pytestmark = pytest.mark.django_db

CLOUD = "cloudinary://key:secret@demo"


def make_file(fmt="PNG", name="photo.png", size=(10, 10)):
    buffer = io.BytesIO()
    Image.new("RGB", size, "green").save(buffer, fmt)
    return SimpleUploadedFile(name, buffer.getvalue(), content_type=f"image/{fmt.lower()}")


def fake_upload(file, **kwargs):
    return {
        "public_id": "agrielevage/products/abc",
        "secure_url": "https://res.cloudinary.com/demo/abc.png",
    }


@pytest.fixture
def mock_cloudinary():
    with (
        patch("apps.catalog.services.cloudinary.uploader.upload", side_effect=fake_upload) as up,
        patch("apps.catalog.services.cloudinary.uploader.destroy") as destroy,
    ):
        up.destroy = destroy
        yield up


def url(product):
    return reverse("products-images", args=[product.id])


@override_settings(CLOUDINARY_URL=CLOUD)
def test_owner_uploads_image(api_client, mock_cloudinary):
    product = ProductFactory()
    api_client.force_authenticate(product.seller.user)

    response = api_client.post(url(product), {"image": make_file()}, format="multipart")

    assert response.status_code == 201
    image = ProductImage.objects.get()
    assert image.product == product
    assert image.url.startswith("https://")
    assert mock_cloudinary.call_count == 1


@override_settings(CLOUDINARY_URL=CLOUD)
def test_other_seller_cannot_upload(api_client, mock_cloudinary):
    product = ProductFactory()
    api_client.force_authenticate(ApprovedSellerProfileFactory().user)
    response = api_client.post(url(product), {"image": make_file()}, format="multipart")
    assert response.status_code == 403
    mock_cloudinary.assert_not_called()


def test_buyer_and_anonymous_cannot_upload(api_client):
    product = ProductFactory()
    assert api_client.post(url(product), {}, format="multipart").status_code == 401
    api_client.force_authenticate(UserFactory())
    assert api_client.post(url(product), {}, format="multipart").status_code == 403


@override_settings(CLOUDINARY_URL=CLOUD)
def test_non_image_is_refused(api_client, mock_cloudinary):
    product = ProductFactory()
    api_client.force_authenticate(product.seller.user)
    fake = SimpleUploadedFile("virus.png", b"not an image", content_type="image/png")
    response = api_client.post(url(product), {"image": fake}, format="multipart")
    assert response.status_code == 400
    mock_cloudinary.assert_not_called()


@override_settings(CLOUDINARY_URL=CLOUD)
def test_unsupported_format_is_refused(api_client, mock_cloudinary):
    product = ProductFactory()
    api_client.force_authenticate(product.seller.user)
    gif = make_file("GIF", "anim.gif")
    response = api_client.post(url(product), {"image": gif}, format="multipart")
    assert response.status_code == 400
    mock_cloudinary.assert_not_called()


@override_settings(CLOUDINARY_URL=CLOUD, PRODUCT_IMAGE_MAX_BYTES=100)
def test_too_large_image_is_refused(api_client, mock_cloudinary):
    product = ProductFactory()
    api_client.force_authenticate(product.seller.user)
    response = api_client.post(
        url(product), {"image": make_file(size=(200, 200))}, format="multipart"
    )
    assert response.status_code == 400
    assert "Mo" in response.data["error"]["details"]["image"][0]


@override_settings(CLOUDINARY_URL=CLOUD, PRODUCT_IMAGE_MAX_COUNT=2)
def test_image_count_is_limited(api_client, mock_cloudinary):
    product = ProductFactory()
    ProductImageFactory.create_batch(2, product=product)
    api_client.force_authenticate(product.seller.user)
    response = api_client.post(url(product), {"image": make_file()}, format="multipart")
    assert response.status_code == 400
    assert ProductImage.objects.count() == 2


def test_missing_file_is_refused(api_client):
    product = ProductFactory()
    api_client.force_authenticate(product.seller.user)
    response = api_client.post(url(product), {}, format="multipart")
    assert response.status_code == 400


@override_settings(CLOUDINARY_URL="")
def test_unconfigured_cloudinary_returns_503(api_client):
    product = ProductFactory()
    api_client.force_authenticate(product.seller.user)
    response = api_client.post(url(product), {"image": make_file()}, format="multipart")
    assert response.status_code == 503
    assert not ProductImage.objects.exists()


@override_settings(CLOUDINARY_URL=CLOUD)
def test_cloudinary_failure_returns_503_and_saves_nothing(api_client):
    product = ProductFactory()
    api_client.force_authenticate(product.seller.user)
    with patch("apps.catalog.services.cloudinary.uploader.upload", side_effect=RuntimeError):
        response = api_client.post(url(product), {"image": make_file()}, format="multipart")
    assert response.status_code == 503
    assert not ProductImage.objects.exists()


@override_settings(CLOUDINARY_URL=CLOUD)
def test_owner_removes_image(api_client, mock_cloudinary):
    image = ProductImageFactory()
    api_client.force_authenticate(image.product.seller.user)
    response = api_client.delete(f"{url(image.product)}?image_id={image.id}")
    assert response.status_code == 204
    assert not ProductImage.objects.exists()


@override_settings(CLOUDINARY_URL=CLOUD)
def test_remove_requires_image_id_and_matching_product(api_client, mock_cloudinary):
    image = ProductImageFactory()
    other = ProductFactory(seller=image.product.seller)
    api_client.force_authenticate(image.product.seller.user)

    assert api_client.delete(url(image.product)).status_code == 400
    assert api_client.delete(f"{url(other)}?image_id={image.id}").status_code == 404
    assert ProductImage.objects.count() == 1


def test_other_seller_cannot_remove_image(api_client):
    image = ProductImageFactory()
    api_client.force_authenticate(ApprovedSellerProfileFactory().user)
    response = api_client.delete(f"{url(image.product)}?image_id={image.id}")
    assert response.status_code == 403
    assert ProductImage.objects.count() == 1
