from django.contrib import admin
from .models import Profile, ProfilePhoto, Ad
from django.utils.html import format_html

class ProfilePhotoInline(admin.TabularInline):
    model = ProfilePhoto
    extra = 0
    readonly_fields = ("preview", "created_at")
    fields = ("image", "preview", "created_at")

    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:60px;border-radius:6px;" />', obj.image.url)
        return ""


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "document_type", "is_documents_verified", "payment_confirmed", "created_at")
    list_filter = ("is_documents_verified", "payment_confirmed", "document_type")
    search_fields = ("user__username", "user__email", "nationality", "city")
    readonly_fields = ("created_at", "updated_at")
    inlines = [ProfilePhotoInline]

    fieldsets = (
        (None, {"fields": ("user",)}),
        ("Documento", {"fields": ("document_type", "document_file", "is_documents_verified")}),
        ("Perfil", {"fields": ("age", "nationality", "city", "description", "payment_confirmed")}),
        ("Tiempos", {"fields": ("created_at", "updated_at")}),
    )

    actions = ("marcar_verificado", "marcar_no_verificado",)

    @admin.action(description="Marcar como verificado")
    def marcar_verificado(self, request, queryset):
        queryset.update(is_documents_verified=True)

    @admin.action(description="Marcar como no verificado")
    def marcar_no_verificado(self, request, queryset):
        queryset.update(is_documents_verified=False)


@admin.register(ProfilePhoto)
class ProfilePhotoAdmin(admin.ModelAdmin):
    list_display = ("id", "profile", "created_at")
    search_fields = ("profile__user__username",)
    readonly_fields = ("created_at",)


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "continent", "country", "city", "is_active", "created_at")
    list_filter = ("is_active", "continent", "country", "city")
    search_fields = ("user__username", "country", "city")
    readonly_fields = ("created_at",)
