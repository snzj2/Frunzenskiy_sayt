from django.contrib import admin

from .models import AboutPageSettings, Direction, DobroCenterAction, DobroCenterPage, Document, DocumentCategory, HomepageSettings, LeadershipMember, Location


@admin.register(Direction)
class DirectionAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "is_active", "updated_at")
    list_editable = ("is_active",)
    list_filter = ("is_active",)
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("title", "address", "phone", "email", "is_active")
    list_editable = ("is_active",)
    list_filter = ("is_active",)
    search_fields = ("title", "address", "phone", "email")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Основное", {"fields": ("title", "address", "is_active")}),
        ("Карта", {"fields": ("latitude", "longitude", "yandex_map_url")}),
        ("Контакты", {"fields": ("working_hours", "phone", "email")}),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(HomepageSettings)
class HomepageSettingsAdmin(admin.ModelAdmin):
    list_display = ("title", "updated_at")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Первый экран", {"fields": ("title", "subtitle", "banner_image")}),
        ("Кнопки", {"fields": ("primary_button_text", "primary_button_url", "secondary_button_text", "secondary_button_url")}),
        ("Количество карточек", {"fields": ("show_latest_news_count", "show_nearest_events_count", "show_clubs_count")}),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(DobroCenterPage)
class DobroCenterPageAdmin(admin.ModelAdmin):
    list_display = ("title", "contact_person", "email", "is_published", "updated_at")
    list_editable = ("is_published",)
    list_filter = ("is_published",)
    search_fields = ("title", "short_description", "content", "contact_person")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Первый экран", {"fields": ("title", "short_description", "hero_image", "is_published")}),
        ("Текст", {"fields": ("content",)}),
        ("Контакты", {"fields": ("contact_person", "phone", "email")}),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(DobroCenterAction)
class DobroCenterActionAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "is_highlighted", "schedule_label", "location", "order", "updated_at")
    list_editable = ("status", "is_highlighted", "order")
    list_filter = ("status", "is_highlighted", "location")
    search_fields = ("title", "short_description", "description", "contact_person", "phone", "email")
    date_hierarchy = "action_datetime"
    readonly_fields = ("created_at", "updated_at")
    autocomplete_fields = ("location",)
    fieldsets = (
        ("Основное", {"fields": ("title", "short_description", "description", "image")}),
        ("Дата и место", {"fields": ("action_datetime", "schedule_text", "location")}),
        ("Публикация", {"fields": ("status", "is_highlighted", "order", "external_url")}),
        ("Контакты", {"fields": ("contact_person", "phone", "email")}),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(AboutPageSettings)
class AboutPageSettingsAdmin(admin.ModelAdmin):
    list_display = ("partners_title", "is_active", "updated_at")
    list_editable = ("is_active",)
    list_filter = ("is_active",)
    search_fields = ("partners_title", "partners_text")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Партнёры", {"fields": ("partners_title", "partners_text", "is_active")}),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(LeadershipMember)
class LeadershipMemberAdmin(admin.ModelAdmin):
    list_display = ("full_name", "position", "phone", "email", "is_active", "order", "updated_at")
    list_editable = ("is_active", "order")
    list_filter = ("is_active",)
    search_fields = ("full_name", "position", "phone", "email")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Основное", {"fields": ("full_name", "position", "photo")}),
        ("Контакты", {"fields": ("phone", "email")}),
        ("Публикация", {"fields": ("is_active", "order")}),
        ("Служебное", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )


@admin.register(DocumentCategory)
class DocumentCategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "slug")
    search_fields = ("title",)
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "published_at", "updated_at")
    list_editable = ("status",)
    list_filter = ("status", "category")
    search_fields = ("title", "description")
    date_hierarchy = "published_at"
    readonly_fields = ("created_at", "updated_at")
