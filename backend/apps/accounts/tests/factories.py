"""Fabriques de données de test (factory_boy)."""

import factory

from apps.accounts.models import SellerProfile, User
from apps.common.choices import Role, SellerStatus, SellerType


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    phone = factory.Sequence(lambda n: f"+2376{n:08d}")
    first_name = "Awa"
    last_name = "Martin"
    role = Role.BUYER

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        password = kwargs.pop("password", "MotdePasse123!")
        return model_class.objects.create_user(password=password, **kwargs)


class SellerProfileFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SellerProfile

    user = factory.SubFactory(UserFactory, role=Role.SELLER)
    business_name = "Ferme d'Essai"
    type = SellerType.INDIVIDUAL
    locality = "Ambam"
    status = SellerStatus.APPROVED
