from django.contrib import admin

from .models import (
    VolunteerProfile,
    Event,
    EventRegistration
)


@admin.register(VolunteerProfile)
class VolunteerProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'volunteer_type',
        'college_name',
        'company_name'
    )

    search_fields = (
        'user__first_name',
        'user__last_name',
        'user__email'
    )

    list_filter = (
        'volunteer_type',
    )


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):

    list_display = (
        'event_name',
        'event_place',
        'event_date',
        'is_published'
    )

    list_filter = (
        'is_published',
        'event_date'
    )

    search_fields = (
        'event_name',
        'event_place'
    )

    list_editable = (
        'is_published',
    )


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):

    list_display = (
        'volunteer',
        'event',
        'registered_at'
    )

    search_fields = (
        'volunteer__email',
        'event__event_name'
    )

    list_filter = (
        'event',
        'registered_at'
    )