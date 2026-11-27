from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_user, name='register'),
    path('', views.login_user, name='login'),
    path('sos/', views.send_sos, name='send_sos'),
    path('sos-ui/', views.sos_trigger, name='sos_ui'),
    path("sos_trigger/", views.sos_trigger, name="sos_trigger"),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_user, name='logout'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('contacts/', views.manage_contacts, name='manage_contacts'),
    path("add_contact/", views.add_contact, name="add_contact"),
    path('contacts/delete/<int:contact_id>/', views.delete_contact, name='delete_contact'),
]