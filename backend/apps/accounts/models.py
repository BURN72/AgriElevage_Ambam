"""Modèles des comptes : utilisateur (téléphone unique) et profil vendeur.

Références : docs/03-architecture.md (modèle de données), docs/01-cahier-des-charges.md.
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.common.choices import Role, SellerStatus, SellerType


class UserManager(BaseUserManager):
    """Manager du compte : l'identifiant de connexion est le numéro de téléphone."""

    use_in_migrations = True

    def _create_user(self, phone, password, **extra_fields):
        if not phone:
            raise ValueError("Le numéro de téléphone est obligatoire.")
        user = self.model(phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, phone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("role", Role.BUYER)
        return self._create_user(phone, password, **extra_fields)

    def create_superuser(self, phone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", Role.ADMIN)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Le superutilisateur doit avoir is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Le superutilisateur doit avoir is_superuser=True.")
        return self._create_user(phone, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Compte de la plateforme, identifié par un numéro de téléphone unique (règle 9)."""

    phone = models.CharField("numéro de téléphone", max_length=20, unique=True)
    email = models.EmailField("adresse e-mail", max_length=254, blank=True, null=True)
    first_name = models.CharField("prénom", max_length=100)
    last_name = models.CharField("nom", max_length=100)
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
        ordering = ("-date_joined",)
        indexes = [models.Index(fields=["role"])]

    def get_full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def full_name(self) -> str:
        return self.get_full_name() or self.phone

    def __str__(self) -> str:
        return f"{self.full_name} ({self.phone})"


class SellerProfile(models.Model):
    """Profil vendeur : exploitation, localité et statut de validation.

    Un vendeur ne publie qu'une fois **validé** par un administrateur (règle 7).
    """

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="seller_profile",
        verbose_name="utilisateur",
    )
    business_name = models.CharField("nom de l'exploitation", max_length=150)
    type = models.CharField(
        "type d'exploitation",
        max_length=20,
        choices=SellerType.choices,
        default=SellerType.INDIVIDUAL,
    )
    locality = models.CharField("localité", max_length=150, blank=True)
    description = models.TextField("description", blank=True)
    status = models.CharField(
        "statut",
        max_length=20,
        choices=SellerStatus.choices,
        default=SellerStatus.PENDING,
    )
    validated_at = models.DateTimeField("date de validation", null=True, blank=True)
    created_at = models.DateTimeField("date de création", auto_now_add=True)

    class Meta:
        verbose_name = "profil vendeur"
        verbose_name_plural = "profils vendeurs"
        ordering = ("-created_at",)
        indexes = [models.Index(fields=["status"])]

    def __str__(self) -> str:
        return f"{self.business_name} ({self.get_status_display()})"

    @property
    def is_approved(self) -> bool:
        return self.status == SellerStatus.APPROVED
