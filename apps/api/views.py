from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone

from apps.clubs.models import Club, Studio, StudioDirection
from apps.core.models import Location, PublishStatus
from apps.events.models import Event
from apps.news.models import News


def health(request):
    return JsonResponse({"status": "ok"})


def _absolute_media_url(request, field):
    if not field:
        return None
    try:
        return request.build_absolute_uri(field.url)
    except ValueError:
        return None


def news_list(request):
    queryset = News.objects.filter(status=PublishStatus.PUBLISHED).select_related("direction", "author")
    search = request.GET.get("q")
    if search:
        queryset = queryset.filter(title__icontains=search)
    data = [
        {
            "id": item.id,
            "title": item.title,
            "slug": item.slug,
            "short_description": item.short_description,
            "direction": item.direction.title if item.direction else None,
            "published_at": item.published_at.isoformat() if item.published_at else None,
            "preview_image": _absolute_media_url(request, item.preview_image),
        }
        for item in queryset[:50]
    ]
    return JsonResponse({"results": data})


def event_list(request):
    queryset = Event.objects.filter(status=Event.Status.PUBLISHED).select_related("direction", "location")
    date_from = request.GET.get("date_from")
    date_to = request.GET.get("date_to")
    direction = request.GET.get("direction")

    # Фильтр по датам учитывает не только дату старта, но и многодневные мероприятия.
    # Поэтому событие, которое началось раньше, но ещё идёт, не пропадёт из календаря/API.
    if date_from:
        queryset = queryset.filter(Q(start_datetime__date__gte=date_from) | Q(end_datetime__date__gte=date_from))
    if date_to:
        queryset = queryset.filter(start_datetime__date__lte=date_to)
    if direction:
        queryset = queryset.filter(direction__slug=direction)

    data = [
        {
            "id": item.id,
            "title": item.title,
            "slug": item.slug,
            "short_description": item.short_description,
            "start_datetime": item.start_datetime.isoformat(),
            "end_datetime": item.end_datetime.isoformat() if item.end_datetime else None,
            "start_date": item.start_datetime.date().isoformat(),
            "end_date": item.end_datetime.date().isoformat() if item.end_datetime else item.start_datetime.date().isoformat(),
            "format": item.format,
            "format_display": item.get_format_display(),
            "direction": item.direction.title if item.direction else None,
            "location": item.location.title if item.location else None,
            "address": item.location.address if item.location else None,
            "age_min": item.age_min,
            "age_max": item.age_max,
            "registration_available": item.is_registration_available,
            "preview_image": _absolute_media_url(request, item.preview_image),
            "detail_url": item.get_absolute_url(),
        }
        for item in queryset.order_by("start_datetime", "title")[:500]
    ]
    return JsonResponse({"now": timezone.now().isoformat(), "results": data})


def club_list(request):
    queryset = Club.objects.exclude(status=Club.Status.ARCHIVED).select_related("location")
    fmt = request.GET.get("format")
    if fmt:
        queryset = queryset.filter(format=fmt)
    data = [
        {
            "id": item.id,
            "title": item.title,
            "slug": item.slug,
            "short_description": item.short_description,
            "location": item.location.title if item.location else None,
            "address": item.location.address if item.location else None,
            "format": item.format,
            "schedule": item.schedule,
            "age_min": item.age_min,
            "age_max": item.age_max,
            "leader_name": item.leader_name,
            "status": item.status,
            "preview_image": _absolute_media_url(request, item.preview_image),
            "detail_image": _absolute_media_url(request, item.detail_image),
        }
        for item in queryset[:100]
    ]
    return JsonResponse({"results": data})


def location_list(request):
    queryset = Location.objects.filter(is_active=True)
    data = [
        {
            "id": item.id,
            "title": item.title,
            "address": item.address,
            "latitude": str(item.latitude) if item.latitude is not None else None,
            "longitude": str(item.longitude) if item.longitude is not None else None,
            "working_hours": item.working_hours,
            "phone": item.phone,
            "email": item.email,
            "yandex_map_url": item.yandex_map_url,
        }
        for item in queryset
    ]
    return JsonResponse({"results": data})



def studio_direction_list(request):
    # Показываем на сайте только направления, к которым уже привязана хотя бы одна неархивная студия.
    # Пустые направления остаются в админке, но не создают лишние заголовки на публичной странице.
    queryset = (
        StudioDirection.objects.filter(is_active=True, studios__status__in=[Studio.Status.ACTIVE, Studio.Status.TEMPORARILY_UNAVAILABLE])
        .distinct()
        .order_by("order", "title")
    )
    data = [
        {
            "id": item.id,
            "title": item.title,
            "slug": item.slug,
            "description": item.description,
            "order": item.order,
        }
        for item in queryset
    ]
    return JsonResponse({"results": data})


def studio_list(request):
    queryset = Studio.objects.exclude(status=Studio.Status.ARCHIVED).select_related("direction", "location")
    direction = request.GET.get("direction")
    cost_type = request.GET.get("cost")
    age = request.GET.get("age")
    if direction:
        queryset = queryset.filter(direction__slug=direction)
    if cost_type:
        queryset = queryset.filter(cost_type=cost_type)
    if age:
        try:
            age_int = int(age)
        except ValueError:
            age_int = None
        if age_int is not None:
            queryset = queryset.filter(Q(age_min__isnull=True) | Q(age_min__lte=age_int), Q(age_max__isnull=True) | Q(age_max__gte=age_int))
    data = [
        {
            "id": item.id,
            "title": item.title,
            "slug": item.slug,
            "short_description": item.short_description,
            "description": item.description,
            "direction": item.direction.title if item.direction else None,
            "direction_slug": item.direction.slug if item.direction else None,
            "direction_description": item.direction.description if item.direction else "",
            "location": item.location.title if item.location else None,
            "address": item.location.address if item.location else None,
            "map_url": item.location.map_url if item.location else "",
            "format": item.format,
            "format_display": item.get_format_display(),
            "schedule": item.schedule,
            "program": item.program,
            "audience": item.audience,
            "important": item.important,
            "age_min": item.age_min,
            "age_max": item.age_max,
            "age_label": item.age_label,
            "cost_type": item.cost_type,
            "cost_label": item.cost_label,
            "teacher_name": item.teacher_name,
            "external_url": item.external_url,
            "status": item.status,
            "detail_url": item.get_absolute_url(),
            "preview_image": _absolute_media_url(request, item.preview_image),
        }
        for item in queryset.order_by("direction__order", "direction__title", "order", "title")[:200]
    ]
    return JsonResponse({"results": data})
