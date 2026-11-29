import factory
from django.contrib.auth.hashers import make_password

from apps.accounts.models import Role, SellerProfile, User


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    phone = factory.Sequence(lambda n: f"+2376{n:08d}")
    first_name = "Awa"
    last_name = "Mbarga"
    role = Role.BUYER
    password = factory.LazyFunction(lambda: make_password("MotDePasse123"))


class SellerFactory(UserFactory):
    role = Role.SELLER


class SellerProfileFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SellerProfile

    user = factory.SubFactory(SellerFactory)
    farm_name = "Ferme Ntoumou"
    locality = "Ambam"
