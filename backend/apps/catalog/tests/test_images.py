"""Upload et suppression des photos de produits (sécurité : type et taille)."""

import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from .factories import ProductFactory, SellerProfileFactory

pytestmark = pytest.mark.django_db


def _png_file(name: str = "produit.png") -> SimpleUploadedFile:
    buffer = io.BytesIO()
    Image.new("RGB", (40, 40), color=(200, 40, 40)).save(buffer, format="PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


def _images_url(product_id: int) -> str:
    return f"/api/v1/products/{product_id}/images/"


def test_owner_can_upload_image(api_client, authenticate):
    product = ProductFactory()
    authenticate(api_client, product.seller.user)

    response = api_client.post(_images_url(product.id), {"image": _png_file()}, format="multipart")

    assert response.status_code == 201
    assert product.images.count() == 1


def test_uploaded_image_appears_as_thumbnail(api_client):
    product = ProductFactory()
    product.images.create(image=_png_file(), order=0)

    response = api_client.get(f"/api/v1/products/{product.id}/")

    assert response.status_code == 200
    assert response.data["thumbnail"]
    assert len(response.data["images"]) == 1


def test_upload_rejects_wrong_file_type(api_client, authenticate):
    product = ProductFactory()
    authenticate(api_client, product.seller.user)
    fake = SimpleUploadedFile("note.txt", b"ce n'est pas une image", content_type="text/plain")

    response = api_client.post(_images_url(product.id), {"image": fake}, format="multipart")

    assert response.status_code == 400
    assert response.data["error"]["details"]["image"][0].startswith("Formats acceptés")
    assert product.images.count() == 0


def test_upload_rejects_oversized_file(api_client, authenticate):
    product = ProductFactory()
    authenticate(api_client, product.seller.user)
    too_big = SimpleUploadedFile(
        "grosse.png", b"0" * (5 * 1024 * 1024 + 1), content_type="image/png"
    )

    response = api_client.post(_images_url(product.id), {"image": too_big}, format="multipart")

    assert response.status_code == 400
    assert "5 Mo" in response.data["error"]["details"]["image"][0]


def test_non_owner_cannot_upload(api_client, authenticate):
    product = ProductFactory()
    other = SellerProfileFactory()
    authenticate(api_client, other.user)

    response = api_client.post(_images_url(product.id), {"image": _png_file()}, format="multipart")

    assert response.status_code == 403


def test_unapproved_seller_cannot_upload(api_client, authenticate):
    from apps.common.choices import SellerStatus

    product = ProductFactory()
    authenticate(api_client, product.seller.user)
    product.seller.status = SellerStatus.SUSPENDED
    product.seller.save(update_fields=["status"])

    response = api_client.post(_images_url(product.id), {"image": _png_file()}, format="multipart")

    assert response.status_code == 403


def test_owner_can_delete_image(api_client, authenticate):
    product = ProductFactory()
    authenticate(api_client, product.seller.user)
    created = api_client.post(_images_url(product.id), {"image": _png_file()}, format="multipart")

    response = api_client.delete(_images_url(product.id), {"image": created.data["id"]})

    assert response.status_code == 204
    assert product.images.count() == 0


def test_delete_without_image_parameter_is_rejected(api_client, authenticate):
    product = ProductFactory()
    authenticate(api_client, product.seller.user)

    response = api_client.delete(_images_url(product.id))

    assert response.status_code == 400
