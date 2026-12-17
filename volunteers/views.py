
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

from django.http import HttpResponse, HttpResponseForbidden

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from .models import (
    Event,
    VolunteerProfile,
    EventRegistration
)

from .forms import VolunteerRegistrationForm


# ==========================================
# HOME PAGE
# ==========================================

def home(request):

    events = Event.objects.filter(
        is_published=True
    ).order_by('-created_at')

    return render(
        request,
        'volunteers/home.html',
        {'events': events}
    )


# ==========================================
# VOLUNTEER REGISTRATION
# ==========================================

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


# ==========================================
# EVENT DETAILS
# ==========================================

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


# ==========================================
# JOIN EVENT
# ==========================================

@login_required
def join_event(request, event_id):

    if request.method != 'POST':

        return redirect(
            'event_detail',
            event_id=event_id
        )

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

    return redirect('dashboard')


# ==========================================
# VOLUNTEER DASHBOARD
# ==========================================

@login_required
def dashboard(request):

    registrations = EventRegistration.objects.filter(
        volunteer=request.user
    ).select_related(
        'event'
    ).order_by('-registered_at')

    return render(
        request,
        'volunteers/dashboard.html',
        {
            'registrations': registrations
        }
    )


# ==========================================
# VOLUNTEER PROFILE
# ==========================================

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


# ==========================================
# EXPORT COMPLETE NGO DATA TO EXCEL
# ==========================================

@login_required
def export_ngo_data(request):

    # Only admin/staff users can export
    if not request.user.is_staff:

        return HttpResponseForbidden(
            "You are not authorized to export data."
        )

    workbook = Workbook()

    # ======================================
    # COMMON EXCEL FORMATTING
    # ======================================

    header_fill = PatternFill(
        fill_type="solid",
        fgColor="1F4E78"
    )

    header_font = Font(
        bold=True,
        color="FFFFFF"
    )

    def format_sheet(sheet):

        sheet.freeze_panes = "A2"

        if sheet.max_row >= 1 and sheet.max_column >= 1:
            sheet.auto_filter.ref = sheet.dimensions

        for cell in sheet[1]:

            cell.fill = header_fill
            cell.font = header_font

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        for column_cells in sheet.columns:

            max_length = max(
                len(str(cell.value or ""))
                for cell in column_cells
            )

            column_letter = get_column_letter(
                column_cells[0].column
            )

            sheet.column_dimensions[
                column_letter
            ].width = min(
                max_length + 3,
                45
            )

    # ======================================
    # SHEET 1: VOLUNTEERS
    # ======================================

    volunteer_sheet = workbook.active

    volunteer_sheet.title = "Volunteers"

    volunteer_sheet.append([
        "Volunteer ID",
        "Username",
        "First Name",
        "Last Name",
        "Email",
        "Volunteer Type",
        "College Name",
        "Course",
        "Year/Semester",
        "Company Name",
        "Registered Events",
        "Total Events Joined",
        "Date Joined"
    ])

    profiles = VolunteerProfile.objects.select_related(
        'user'
    ).prefetch_related(
        'user__eventregistration_set__event'
    ).order_by(
        'user__id'
    )

    for profile in profiles:

        user = profile.user

        # Retrieve all events joined by volunteer
        registrations = user.eventregistration_set.all()

        event_names = [
            registration.event.event_name
            for registration in registrations
        ]

        registered_events = "\n".join(
            event_names
        )

        volunteer_sheet.append([

            user.id,

            user.username,

            user.first_name,

            user.last_name,

            user.email,

            profile.get_volunteer_type_display(),

            profile.college_name,

            profile.course,

            profile.year_sem,

            profile.company_name,

            registered_events,

            len(event_names),

            user.date_joined.strftime(
                "%Y-%m-%d"
            )

        ])

    # Enable text wrapping for event names
    for row in volunteer_sheet.iter_rows(
        min_row=2,
        min_col=11,
        max_col=11
    ):

        for cell in row:

            cell.alignment = Alignment(
                wrap_text=True,
                vertical="top"
            )

    format_sheet(volunteer_sheet)

    volunteer_sheet.column_dimensions[
        "K"
    ].width = 45

    # ======================================
    # SHEET 2: EVENTS
    # ======================================

    event_sheet = workbook.create_sheet(
        title="Events"
    )

    event_sheet.append([
        "Event ID",
        "Event Name",
        "Event Place",
        "Description",
        "Event Date",
        "Published Status",
        "Created At"
    ])

    events = Event.objects.all().order_by(
        'id'
    )

    for event in events:

        event_sheet.append([

            event.id,

            event.event_name,

            event.event_place,

            event.description,

            event.event_date.strftime(
                "%Y-%m-%d"
            ) if event.event_date else "",

            "Public" if event.is_published else "Hidden",

            event.created_at.strftime(
                "%Y-%m-%d %H:%M"
            )

        ])

    format_sheet(event_sheet)

    # ======================================
    # SHEET 3: EVENT REGISTRATIONS
    # ======================================

    registration_sheet = workbook.create_sheet(
        title="Event Registrations"
    )

    registration_sheet.append([
        "Registration ID",
        "Volunteer ID",
        "Volunteer Name",
        "Email",
        "Volunteer Type",
        "College Name",
        "Course",
        "Year/Semester",
        "Company Name",
        "Event ID",
        "Event Name",
        "Event Place",
        "Event Date",
        "Registration Date"
    ])

    registrations = EventRegistration.objects.select_related(
        'volunteer',
        'event',
        'volunteer__volunteerprofile'
    ).order_by(
        'id'
    )

    for registration in registrations:

        user = registration.volunteer

        event = registration.event

        profile = getattr(
            user,
            'volunteerprofile',
            None
        )

        registration_sheet.append([

            registration.id,

            user.id,

            user.get_full_name() or user.username,

            user.email,

            profile.get_volunteer_type_display()
            if profile else "",

            profile.college_name
            if profile else "",

            profile.course
            if profile else "",

            profile.year_sem
            if profile else "",

            profile.company_name
            if profile else "",

            event.id,

            event.event_name,

            event.event_place,

            event.event_date.strftime(
                "%Y-%m-%d"
            ) if event.event_date else "",

            registration.registered_at.strftime(
                "%Y-%m-%d %H:%M"
            )

        ])

    format_sheet(registration_sheet)

    # ======================================
    # DOWNLOAD EXCEL FILE
    # ======================================

    response = HttpResponse(
        content_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

    response["Content-Disposition"] = (
        'attachment; filename="NGO_Complete_Report.xlsx"'
    )

    workbook.save(response)

    return response
