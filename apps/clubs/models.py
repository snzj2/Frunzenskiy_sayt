from django.db import models
from django.utils.text import slugify
from django.urls import reverse

from apps.core.models import TimeStampedModel


class Club(TimeStampedModel):
    class Format(models.TextChoices):
        OFFLINE = "offline", "Очно"
        ONLINE = "online", "Дистанционно"
        MIXED = "mixed", "Смешанный формат"

    class Status(models.TextChoices):
        ACTIVE = "active", "Активен"
        TEMPORARILY_UNAVAILABLE = "temporarily_unavailable", "Временно недоступен"
        ARCHIVED = "archived", "Архив"

    title = models.CharField("Название", max_length=255)
    slug = models.SlugField("URL-адрес", max_length=255, unique=True, blank=True, allow_unicode=True)
    short_description = models.TextField("Краткое описание", max_length=500, blank=True)
    description = models.TextField("Описание")
    preview_image = models.ImageField("Превью", upload_to="clubs/previews/%Y/%m/", blank=True, null=True)
    detail_image = models.ImageField("Фото для страницы клуба", upload_to="clubs/details/%Y/%m/", blank=True, null=True)
    location = models.ForeignKey(
        "core.Location",
        verbose_name="Площадка",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clubs",
    )
    format = models.CharField("Формат", max_length=20, choices=Format.choices, default=Format.OFFLINE)
    schedule = models.TextField("Расписание", blank=True)
    age_min = models.PositiveIntegerField("Минимальный возраст", null=True, blank=True)
    age_max = models.PositiveIntegerField("Максимальный возраст", null=True, blank=True)
    leader_name = models.CharField("Руководитель", max_length=255, blank=True)
    contact_phone = models.CharField("Телефон", max_length=50, blank=True)
    contact_email = models.EmailField("Email", blank=True)
    social_url = models.URLField("Соцсеть / внешняя ссылка", blank=True)
    is_main = models.BooleanField("Показывать на главной", default=False)
    status = models.CharField("Статус", max_length=40, choices=Status.choices, default=Status.ACTIVE)
    events = models.ManyToManyField("events.Event", verbose_name="Связанные мероприятия", blank=True, related_name="clubs")

    class Meta:
        ordering = ["title"]
        verbose_name = "Клуб / площадка"
        verbose_name_plural = "Клубы / площадки"
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["is_main"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("pages:club_detail", kwargs={"slug": self.slug})

    def __str__(self) -> str:
        return self.title


class StudioDirection(TimeStampedModel):
    title = models.CharField("Название направления студий", max_length=255, unique=True)
    slug = models.SlugField("URL-адрес", max_length=255, unique=True, blank=True, allow_unicode=True)
    description = models.TextField("Описание направления", blank=True)
    is_active = models.BooleanField("Показывать на сайте", default=True)
    order = models.PositiveSmallIntegerField("Порядок вывода", default=100)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Направление студий"
        verbose_name_plural = "Направления студий"
        indexes = [models.Index(fields=["is_active", "order"])]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.title


class Studio(TimeStampedModel):
    class Format(models.TextChoices):
        OFFLINE = "offline", "Очно"
        ONLINE = "online", "Дистанционно"
        MIXED = "mixed", "Смешанный формат"

    class CostType(models.TextChoices):
        FREE = "free", "Бесплатно"
        PAID = "paid", "Платно"

    class Status(models.TextChoices):
        ACTIVE = "active", "Идёт набор"
        TEMPORARILY_UNAVAILABLE = "temporarily_unavailable", "Временно недоступна"
        ARCHIVED = "archived", "Архив"

    title = models.CharField("Название студии", max_length=255)
    slug = models.SlugField("URL-адрес", max_length=255, unique=True, blank=True, allow_unicode=True)
    short_description = models.TextField("Краткое описание", max_length=500, blank=True)
    description = models.TextField("О студии")
    preview_image = models.ImageField("Превью", upload_to="studios/previews/%Y/%m/", blank=True, null=True)
    direction = models.ForeignKey(
        StudioDirection,
        verbose_name="Направление студии",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="studios",
    )
    location = models.ForeignKey(
        "core.Location",
        verbose_name="Площадка",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="studios",
    )
    format = models.CharField("Формат", max_length=20, choices=Format.choices, default=Format.OFFLINE)
    schedule = models.TextField("Расписание", blank=True)
    program = models.TextField("Что будет на занятиях", blank=True)
    audience = models.TextField("Кому подойдёт", blank=True)
    important = models.TextField("Важно", blank=True)
    age_min = models.PositiveIntegerField("Минимальный возраст", null=True, blank=True)
    age_max = models.PositiveIntegerField("Максимальный возраст", null=True, blank=True)
    cost_type = models.CharField("Стоимость", max_length=20, choices=CostType.choices, default=CostType.FREE)
    cost_text = models.CharField("Текст стоимости", max_length=255, blank=True)
    teacher_name = models.CharField("Педагог / руководитель", max_length=255, blank=True)
    contact_phone = models.CharField("Телефон", max_length=50, blank=True)
    contact_email = models.EmailField("Email", blank=True)
    social_url = models.URLField("Соцсеть / внешняя ссылка", blank=True)
    external_url = models.URLField("Ссылка на запись / подробности", blank=True)
    is_highlighted = models.BooleanField("Выделить на сайте", default=False)
    status = models.CharField("Статус", max_length=40, choices=Status.choices, default=Status.ACTIVE)
    order = models.PositiveSmallIntegerField("Порядок вывода", default=100)

    class Meta:
        ordering = ["direction__order", "direction__title", "order", "title"]
        verbose_name = "Студия"
        verbose_name_plural = "Студии"
        indexes = [
            models.Index(fields=["status", "is_highlighted"]),
            models.Index(fields=["order"]),
            models.Index(fields=["age_min", "age_max"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("pages:studio_detail", kwargs={"slug": self.slug})

    @property
    def age_label(self) -> str:
        if self.age_min and self.age_max:
            return f"{self.age_min}–{self.age_max} лет"
        if self.age_min:
            return f"от {self.age_min} лет"
        if self.age_max:
            return f"до {self.age_max} лет"
        return "Возраст уточняется"

    @property
    def cost_label(self) -> str:
        if self.cost_text:
            return self.cost_text
        return self.get_cost_type_display()

    def __str__(self) -> str:
        return self.title
