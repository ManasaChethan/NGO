from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from django.contrib.auth.models import User

from .models import (
    Event,
    VolunteerProfile,
    EventRegistration
)

from .forms import VolunteerRegistrationForm


# HOME PAGE

def home(request):

    events = Event.objects.filter(
        is_published=True
    ).order_by('-created_at')

    return render(
        request,
        'volunteers/home.html',
        {'events': events}
    )


# VOLUNTEER REGISTRATION

def register(request):

    event_id = request.GET.get('event')

    if request.method == 'POST':

        event_id = request.POST.get('event_id')

        form = VolunteerRegistrationForm(
            request.POST
        )

        if form.is_valid():

            email = form.cleaned_data['email']

            user = form.save(commit=False)

            user.username = email

            user.email = email

            user.set_password(
                form.cleaned_data['password']
            )

            user.save()

            VolunteerProfile.objects.create(
                user=user,

                volunteer_type=form.cleaned_data[
                    'volunteer_type'
                ],

                college_name=form.cleaned_data[
                    'college_name'
                ],

                course=form.cleaned_data[
                    'course'
                ],

                year_sem=form.cleaned_data[
                    'year_sem'
                ],

                company_name=form.cleaned_data[
                    'company_name'
                ]
            )

            login(request, user)

            if event_id:
                event = Event.objects.filter(
                    id=event_id,
                    is_published=True
                ).first()

                if event:
                    EventRegistration.objects.get_or_create(
                        volunteer=user,
                        event=event
                    )

            messages.success(
                request,
                'Registration successful!'
            )

            return redirect('dashboard')

    else:

        form = VolunteerRegistrationForm()

    return render(
        request,
        'registration/register.html',
        {
            'form': form,
            'event_id': event_id
        }
    )


# EVENT DETAILS

def event_detail(request, event_id):

    event = get_object_or_404(
        Event,
        id=event_id
    )

    if not event.is_published:
        if not request.user.is_staff:
            return redirect('home')

    already_joined = False

    if request.user.is_authenticated:

        already_joined = EventRegistration.objects.filter(
            volunteer=request.user,
            event=event
        ).exists()

    return render(
        request,
        'volunteers/event_detail.html',
        {
            'event': event,
            'already_joined': already_joined
        }
    )


# JOIN EVENT

@login_required
def join_event(request, event_id):

    if request.method != 'POST':
        return redirect('event_detail', event_id=event_id)

    event = get_object_or_404(
        Event,
        id=event_id,
        is_published=True
    )

    registration, created = EventRegistration.objects.get_or_create(
        volunteer=request.user,
        event=event
    )

    if created:
        messages.success(
            request,
            'You have successfully joined the event!'
        )
    else:
        messages.info(
            request,
            'You have already joined this event.'
        )

    return redirect(
        'dashboard'
    )


# VOLUNTEER DASHBOARD

@login_required
def dashboard(request):

    registrations = EventRegistration.objects.filter(
        volunteer=request.user
    ).select_related('event').order_by('-registered_at')

    return render(
        request,
        'volunteers/dashboard.html',
        {
            'registrations': registrations
        }
    )


# VOLUNTEER PROFILE

@login_required
def profile(request):

    volunteer_profile = get_object_or_404(
        VolunteerProfile,
        user=request.user
    )

    return render(
        request,
        'volunteers/profile.html',
        {
            'profile': volunteer_profile
        }
    )