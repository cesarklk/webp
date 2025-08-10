from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    DOCUMENT_TYPES = (
        ("dni", "DNI"),
        ("pasaporte", "Pasaporte"),
    )

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES, blank=True)
    document_file = models.FileField(upload_to="documents/", blank=True, null=True)
    is_documents_verified = models.BooleanField(default=False)
    # Fase 3: campos de perfil
    age = models.PositiveIntegerField(null=True, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    # Marcador de pago confirmado (a falta de integración Stripe en Fase 5)
    payment_confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile({self.user.username})"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    # Ensure profile exists
    Profile.objects.get_or_create(user=instance)


class ProfilePhoto(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="profile_photos/")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ProfilePhoto({self.profile.user.username})"


class Ad(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ads")
    created_at = models.DateTimeField(auto_now_add=True)
    continent = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    summary = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Ad({self.user.username} - {self.country}/{self.city})"
