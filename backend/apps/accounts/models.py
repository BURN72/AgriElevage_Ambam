"""Account models: custom user identified by phone number."""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

from .validators import normalize_phone


class Role(models.TextChoices):
    BUYER = "buyer", "Acheteur"
    SELLER = "seller", "Vendeur"
    ADMIN = "admin", "Administrateur"


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, phone, password=None, **extra_fields):
        if not phone:
            raise ValueError("Le numéro de téléphone est obligatoire.")
        extra_fields.setdefault("role", Role.BUYER)
        user = self.model(phone=normalize_phone(phone), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None, **extra_fields):
        extra_fields["role"] = Role.ADMIN
        extra_fields["is_staff"] = True
        extra_fields["is_superuser"] = True
        return self.create_user(phone, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    phone = models.CharField("téléphone", max_length=16, unique=True)
    email = models.EmailField("email", blank=True, default="")
    first_name = models.CharField("prénom", max_length=100)
    last_name = models.CharField("nom", max_length=100)
    locality = models.CharField("localité", max_length=100, blank=True, default="")
    role = models.CharField("rôle", max_length=10, choices=Role.choices, default=Role.BUYER)
    is_active = models.BooleanField("actif", default=True)
    is_staff = models.BooleanField("accès à l'administration", default=False)
    date_joined = models.DateTimeField("date de création", default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        verbose_name = "utilisateur"
        verbose_name_plural = "utilisateurs"

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.phone})"


class SellerType(models.TextChoices):
    INDIVIDUAL = "individual", "Individuel"
    GIC = "gic", "GIC"
    COOPERATIVE = "cooperative", "Coopérative"


class SellerStatus(models.TextChoices):
    PENDING = "pending", "En attente de validation"
    APPROVED = "approved", "Validé"
    REJECTED = "rejected", "Rejeté"
    SUSPENDED = "suspended", "Suspendu"


class SellerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="seller_profile")
    farm_name = models.CharField("nom d'exploitation", max_length=150, blank=True, default="")
    seller_type = models.CharField(
        "type", max_length=12, choices=SellerType.choices, default=SellerType.INDIVIDUAL
    )
    locality = models.CharField("localité", max_length=100, blank=True, default="")
    description = models.TextField("description", blank=True, default="")
    status = models.CharField(
        "statut", max_length=10, choices=SellerStatus.choices, default=SellerStatus.PENDING
    )
    validated_at = models.DateTimeField("date de validation", null=True, blank=True)

    class Meta:
        verbose_name = "profil vendeur"
        verbose_name_plural = "profils vendeur"

    def __str__(self):
        return self.farm_name or str(self.user)
