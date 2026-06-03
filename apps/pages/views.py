from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from apps.applications.models import Application
from apps.clubs.models import Club, Studio
from apps.core.models import AboutPageSettings, Direction, DobroCenterAction, DobroCenterPage, Document, DocumentCategory, HomepageSettings, LeadershipMember, Location, PublishStatus
from apps.events.models import Event
from apps.news.models import News

from .forms import BaseApplicationForm, FeedbackForm


def _published_news():
    return News.objects.filter(status=PublishStatus.PUBLISHED).select_related("direction", "author")


def _published_events():
    return Event.objects.filter(status=Event.Status.PUBLISHED).select_related("direction", "location")


def _current_or_upcoming_events():
    """Мероприятия, которые ещё актуальны: будущие или уже начались, но не закончились."""
    now = timezone.now()
    return _published_events().filter(Q(start_datetime__gte=now) | Q(end_datetime__gte=now)).order_by("start_datetime")


def _calendar_events(limit=500):
    """Данные для календаря на главной.

    Берём опубликованные мероприятия не только по дате старта: JS ниже умеет показывать
    многодневные события на каждом дне между началом и окончанием.
    """
    return _published_events().order_by("start_datetime", "title")[:limit]


def _active_clubs():
    return Club.objects.exclude(status=Club.Status.ARCHIVED).select_related("location")


def _active_studios():
    return Studio.objects.exclude(status=Studio.Status.ARCHIVED).select_related("direction", "location")


def _paginate(request, queryset, per_page=9):
    paginator = Paginator(queryset, per_page)
    return paginator.get_page(request.GET.get("page"))


def home(request):
    settings = HomepageSettings.objects.order_by("-updated_at").first()
    news_count = settings.show_latest_news_count if settings else 3
    events_count = settings.show_nearest_events_count if settings else 3
    clubs_count = settings.show_clubs_count if settings else 6
    current_events = _current_or_upcoming_events()

    context = {
        "home_settings": settings,
        "main_news": _published_news().filter(is_main=True)[:news_count] or _published_news()[:news_count],
        "main_events": current_events[:events_count],
        "calendar_events": _calendar_events(),
        "main_clubs": _active_clubs().filter(is_main=True)[:clubs_count] or _active_clubs()[:clubs_count],
        "locations": Location.objects.filter(is_active=True).order_by("title"),
    }
    return render(request, "site/home.html", context)


def news_list(request):
    queryset = _published_news()
    q = request.GET.get("q", "").strip()
    direction = request.GET.get("direction", "").strip()
    if q:
        queryset = queryset.filter(Q(title__icontains=q) | Q(short_description__icontains=q) | Q(content__icontains=q))
    if direction:
        queryset = queryset.filter(direction__slug=direction)
    context = {
        "page_obj": _paginate(request, queryset, 9),
        "directions": Direction.objects.filter(is_active=True),
        "selected_direction": direction,
        "q": q,
    }
    return render(request, "site/news_list.html", context)


def news_detail(request, slug):
    news = get_object_or_404(_published_news(), slug=slug)
    return render(request, "site/news_detail.html", {"news": news})


def events_list(request):
    queryset = _published_events().order_by("start_datetime")
    q = request.GET.get("q", "").strip()
    direction = request.GET.get("direction", "").strip()
    fmt = request.GET.get("format", "").strip()
    if q:
        queryset = queryset.filter(Q(title__icontains=q) | Q(short_description__icontains=q) | Q(description__icontains=q))
    if direction:
        queryset = queryset.filter(direction__slug=direction)
    if fmt:
        queryset = queryset.filter(format=fmt)
    context = {
        "page_obj": _paginate(request, queryset, 9),
        "directions": Direction.objects.filter(is_active=True),
        "selected_direction": direction,
        "selected_format": fmt,
        "formats": Event.Format.choices,
        "q": q,
    }
    return render(request, "site/events_list.html", context)


def event_detail(request, slug):
    event = get_object_or_404(_published_events(), slug=slug)
    form = BaseApplicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        application = form.save(commit=False)
        application.application_type = Application.Type.EVENT
        application.event = event
        application.save()
        messages.success(request, "Заявка на мероприятие отправлена. Сотрудник центра свяжется с вами.")
        return redirect("pages:event_detail", slug=event.slug)
    return render(request, "site/event_detail.html", {"event": event, "form": form})


def _studio_groups_for_page():
    """Группы студий для блока «Студии и направления».

    Студии выводятся только из модели Studio. В коде больше нет демо-HTML: если в админке
    не создано ни одной активной студии, блок остаётся пустым.
    """
    studios = list(_active_studios().order_by("direction__order", "direction__title", "order", "title"))
    groups = []
    current_key = object()

    for studio in studios:
        key = studio.direction_id or 0
        if key != current_key:
            current_key = key
            direction = studio.direction
            groups.append(
                {
                    "direction": direction,
                    "slug": direction.slug if direction else "none",
                    "title": direction.title if direction else "Без направления",
                    "description": direction.description if direction else "",
                    "studios": [],
                }
            )
        groups[-1]["studios"].append(studio)

    return groups, len(studios)


def clubs_list(request):
    queryset = _active_clubs()
    q = request.GET.get("q", "").strip()
    fmt = request.GET.get("format", "").strip()
    if q:
        queryset = queryset.filter(Q(title__icontains=q) | Q(short_description__icontains=q) | Q(description__icontains=q) | Q(leader_name__icontains=q))
    if fmt:
        queryset = queryset.filter(format=fmt)

    studio_groups, studios_total = _studio_groups_for_page()
    context = {
        "page_obj": _paginate(request, queryset, 9),
        "selected_format": fmt,
        "formats": Club.Format.choices,
        "q": q,
        "studio_groups": studio_groups,
        "studios_total": studios_total,
    }
    return render(request, "site/clubs_list.html", context)


def club_detail(request, slug):
    club = get_object_or_404(_active_clubs(), slug=slug)
    form = BaseApplicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        application = form.save(commit=False)
        application.application_type = Application.Type.CLUB
        application.club = club
        application.save()
        messages.success(request, "Заявка в клуб отправлена. Сотрудник центра свяжется с вами.")
        return redirect("pages:club_detail", slug=club.slug)
    return render(request, "site/club_detail.html", {"club": club, "form": form})


def studio_detail(request, slug):
    studio = get_object_or_404(_active_studios(), slug=slug)
    form = BaseApplicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        application = form.save(commit=False)
        application.application_type = Application.Type.CLUB
        application.studio = studio
        application.save()
        messages.success(request, "Заявка в студию отправлена. Сотрудник центра свяжется с вами.")
        return redirect("pages:studio_detail", slug=studio.slug)
    return render(request, "site/studio_detail.html", {"studio": studio, "form": form})


def documents(request):
    docs = Document.objects.filter(status=PublishStatus.PUBLISHED).select_related("category")
    categories = DocumentCategory.objects.filter(documents__status=PublishStatus.PUBLISHED).distinct().order_by("title")
    return render(request, "site/documents.html", {"documents": docs, "categories": categories})


def dobrocenter(request):
    page = DobroCenterPage.objects.filter(is_published=True).order_by("-updated_at").first()
    actions = (
        DobroCenterAction.objects.filter(status=DobroCenterAction.Status.PUBLISHED)
        .select_related("location")
        .order_by("-is_highlighted", "order", "action_datetime", "title")
    )
    volunteer_form = FeedbackForm(request.POST or None)
    if request.method == "POST" and volunteer_form.is_valid():
        application = volunteer_form.save(commit=False)
        application.application_type = Application.Type.FEEDBACK
        application.comment = f"Заявка волонтёра. {application.comment}".strip()
        application.save()
        messages.success(request, "Заявка волонтёра отправлена. Сотрудник Доброцентра свяжется с вами.")
        return redirect(f"{reverse('pages:dobrocenter')}#volunteer-form")
    return render(request, "site/dobrocenter.html", {"page": page, "actions": actions, "volunteer_form": volunteer_form})


def contacts(request):
    form = FeedbackForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        application = form.save(commit=False)
        application.application_type = Application.Type.FEEDBACK
        application.save()
        messages.success(request, "Сообщение отправлено. Спасибо за обращение!")
        return redirect("pages:contacts")
    return render(request, "site/contacts.html", {"locations": Location.objects.filter(is_active=True).order_by("title"), "form": form})


def about(request):
    about_settings = AboutPageSettings.objects.filter(is_active=True).order_by("-updated_at").first()
    leadership_members = LeadershipMember.objects.filter(is_active=True).order_by("order", "full_name")
    return render(request, "site/about.html", {"about_settings": about_settings, "leadership_members": leadership_members})


def anticorruption(request):
    docs = (
        Document.objects.filter(
            status=PublishStatus.PUBLISHED,
            category__title__icontains="корруп",
        )
        .select_related("category")
        .order_by("-published_at", "title")
    )
    return render(request, "site/anticorruption.html", {"documents": docs})
