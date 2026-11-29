import factory
from django.contrib.auth.hashers import make_password

from apps.accounts.models import Role, User


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    phone = factory.Sequence(lambda n: f"+2376{n:08d}")
    first_name = "Awa"
    last_name = "Mbarga"
    role = Role.BUYER
    password = factory.LazyFunction(lambda: make_password("MotDePasse123"))
