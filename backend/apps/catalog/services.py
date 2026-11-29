"""Catalog business logic: product images (validation and Cloudinary upload)."""

from urllib.parse import urlparse

import cloudinary
import cloudinary.uploader
from django.conf import settings
from django.db import transaction
from PIL import Image, UnidentifiedImageError
from rest_framework.exceptions import APIException, ValidationError

from .models import Product, ProductImage

ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


class ImageServiceUnavailable(APIException):
    status_code = 503
    default_detail = "Le service d'images est indisponible. Réessayez plus tard."
    default_code = "image_service_unavailable"


def validate_image(file):
    """Check size and real image type (not only the file name)."""
    if file.size > settings.PRODUCT_IMAGE_MAX_BYTES:
        max_mb = settings.PRODUCT_IMAGE_MAX_BYTES // (1024 * 1024)
        raise ValidationError({"image": [f"L'image ne doit pas dépasser {max_mb} Mo."]})
    try:
        with Image.open(file) as img:
            img.verify()
            image_format = img.format
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise ValidationError({"image": ["Le fichier envoyé n'est pas une image valide."]}) from exc
    finally:
        file.seek(0)
    if image_format not in ALLOWED_IMAGE_FORMATS:
        raise ValidationError({"image": ["Formats acceptés : JPEG, PNG ou WebP."]})


def _configure_cloudinary():
    if not settings.CLOUDINARY_URL:
        raise ImageServiceUnavailable()
    parsed = urlparse(settings.CLOUDINARY_URL)
    cloudinary.config(
        cloud_name=parsed.hostname,
        api_key=parsed.username,
        api_secret=parsed.password,
        secure=True,
    )


def add_product_image(product: Product, file) -> ProductImage:
    """Validate, upload to Cloudinary and attach an image to the product."""
    validate_image(file)
    with transaction.atomic():
        # Lock the product row so two simultaneous uploads cannot exceed the limit.
        product = Product.objects.select_for_update().get(pk=product.pk)
        count = product.images.count()
        if count >= settings.PRODUCT_IMAGE_MAX_COUNT:
            raise ValidationError(
                {
                    "image": [
                        f"Un produit accepte {settings.PRODUCT_IMAGE_MAX_COUNT} photos au maximum."
                    ]
                }
            )
        _configure_cloudinary()
        try:
            result = cloudinary.uploader.upload(file, folder="agrielevage/products")
        except Exception as exc:  # the SDK raises several error types
            raise ImageServiceUnavailable() from exc
        return ProductImage.objects.create(
            product=product,
            public_id=result["public_id"],
            url=result["secure_url"],
            position=count,
        )


def remove_product_image(image: ProductImage) -> None:
    """Delete the image record, then try to delete it on Cloudinary (best effort)."""
    public_id = image.public_id
    image.delete()
    try:
        _configure_cloudinary()
        cloudinary.uploader.destroy(public_id)
    except Exception:  # an orphan file on Cloudinary is harmless
        pass
