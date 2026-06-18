from django.contrib import admin

from .models import Club, Studio, StudioDirection


@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "location", "format", "leader_name", "social_url", "is_main")
    list_editable = ("status", "location", "format", "is_main")
    list_filter = ("status", "format", "location", "is_main")
    search_fields = ("title", "short_description", "description", "leader_name", "contact_phone", "contact_email", "social_url")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("location",)
    filter_horizontal = ("events",)
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Основное", {"fields": ("title", "slug", "short_description", "description", "preview_image", "detail_image")} ),
        ("Площадка клуба", {"fields": ("location", "format", "status", "is_main")} ),
        ("Расписание и возраст", {"fields": ("schedule", "age_min", "age_max")} ),
        ("Контакты", {"fields": ("leader_name", "contact_phone", "contact_email", "social_url")} ),
        ("Связи", {"fields": ("events",)} ),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)} ),
    )


@admin.register(StudioDirection)
class StudioDirectionAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "is_active", "order", "updated_at")
    list_editable = ("is_active", "order")
    list_filter = ("is_active",)
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Направление", {"fields": ("title", "slug", "description", "is_active", "order")} ),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)} ),
    )


@admin.register(Studio)
class StudioAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "direction", "age_range", "cost_label", "location", "is_highlighted", "order")
    list_editable = ("status", "direction", "is_highlighted", "order")
    list_filter = ("status", "direction", "cost_type", "format", "location", "is_highlighted")
    search_fields = ("title", "short_description", "description", "program", "audience", "important", "teacher_name", "contact_phone", "contact_email")
    prepopulated_fields = {"slug": ("title",)}
    autocomplete_fields = ("direction", "location")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Основное", {"fields": ("title", "slug", "short_description", "description", "preview_image")} ),
        ("Направление и площадка студии", {"fields": ("direction", "location", "format", "status", "is_highlighted", "order")} ),
        ("Возраст и стоимость", {"fields": ("age_min", "age_max", "cost_type", "cost_text")} ),
        ("Содержание", {"fields": ("schedule", "program", "audience", "important")} ),
        ("Контакты и запись", {"fields": ("teacher_name", "contact_phone", "contact_email", "external_url")} ),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)} ),
    )

    @admin.display(description="Возраст")
    def age_range(self, obj):
        return obj.age_label
