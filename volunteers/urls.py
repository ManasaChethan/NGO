from django.urls import path

from django.contrib.auth import views as auth_views

from . import views

from .forms import VolunteerLoginForm


urlpatterns = [

    path(
        '',
        views.home,
        name='home'
    ),

    path(
        'register/',
        views.register,
        name='register'
    ),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html',
            authentication_form=VolunteerLoginForm
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path(
        'event/<int:event_id>/',
        views.event_detail,
        name='event_detail'
    ),

    path(
        'join/<int:event_id>/',
        views.join_event,
        name='join_event'
    ),

    path(
        'dashboard/',
        views.dashboard,
        name='dashboard'
    ),

    path(
        'profile/',
        views.profile,
        name='profile'
    ),
    path(
        'reports/export-data/',
        views.export_ngo_data,
        name='export_ngo_data'
    ),
]