from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.contrib.auth.models import User
from django.utils import timezone
from django.contrib.admin.views.decorators import staff_member_required
from .models import SOSAlert, TrustedContact
from .forms import TrustedContactForm
from .utils import send_sos_email, send_sos_sms
import os
import requests

# User Registration
def register_user(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

# User Login
def login_user(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

# User Logout
def logout_user(request):
    logout(request)
    return redirect('login')

# SOS Trigger Page (GET + POST)
@login_required
def sos_trigger(request):
    if request.method == 'POST':
        username = request.user.username
        message = (
            request.POST.get('custom_message')
            or request.POST.get('message')
            or 'Silent SOS Triggered'
        )

        try:
            latitude = float(request.POST.get('latitude', '').strip())
            longitude = float(request.POST.get('longitude', '').strip())
        except ValueError:
            latitude = None
            longitude = None

        # Prevent duplicate alerts within 10 seconds
        last_alert = SOSAlert.objects.filter(user=request.user).order_by('-timestamp').first()
        if last_alert and (timezone.now() - last_alert.timestamp).total_seconds() < 10:
            return redirect('dashboard')

        # Save alert only if location is valid
        if latitude is not None and longitude is not None:
            alert = SOSAlert.objects.create(
                user=request.user,
                message=message,
                latitude=latitude,
                longitude=longitude
            )

            # Notify trusted contacts
            contacts = TrustedContact.objects.filter(user=request.user)
            for contact in contacts:
                try:
                    if contact.email:
                        send_sos_email(contact.email, username, message, latitude, longitude)
                    if contact.phone:
                        send_sos_sms(contact.phone, username, message, latitude, longitude)
                except Exception as e:
                    print(f"Notification failed for {contact}: {e}")

        return redirect('dashboard')

    return render(request, 'sos_trigger.html')

# SOS API Endpoint (for external POST requests)
@csrf_exempt
def send_sos(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        message = request.POST.get('message', 'Silent SOS Triggered')

        try:
            latitude = float(request.POST.get('latitude', '').strip())
            longitude = float(request.POST.get('longitude', '').strip())
        except ValueError:
            latitude = None
            longitude = None

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return JsonResponse({'error': 'User not found'}, status=404)

        if latitude is not None and longitude is not None:
            SOSAlert.objects.create(
                user=user,
                latitude=latitude,
                longitude=longitude,
                message=message
            )

            contacts = TrustedContact.objects.filter(user=user)
            for contact in contacts:
                try:
                    if contact.email:
                        send_sos_email(contact.email, username, message, latitude, longitude)
                    if contact.phone:
                        send_sos_sms(contact.phone, username, message, latitude, longitude)
                except Exception as e:
                    print(f"Notification failed for {contact}: {e}")

            return JsonResponse({'status': 'SOS alert sent successfully'})

        return JsonResponse({'error': 'Invalid location data'}, status=400)

    return JsonResponse({'error': 'Invalid request method'}, status=400)

# Admin Dashboard
@staff_member_required
def admin_dashboard(request):
    all_alerts = SOSAlert.objects.all().order_by('-timestamp')
    return render(request, 'admin_dashboard.html', {'alerts': all_alerts})

# Manage Contacts
@login_required
def manage_contacts(request):
    contacts = TrustedContact.objects.filter(user=request.user)

    if request.method == 'POST':
        form = TrustedContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.user = request.user
            contact.save()
            messages.success(request, 'Contact added successfully!')
            return redirect('manage_contacts')
    else:
        form = TrustedContactForm()

    return render(request, 'contacts.html', {'form': form, 'contacts': contacts})

@login_required
def dashboard(request):
    alerts = SOSAlert.objects.filter(user=request.user).order_by('-timestamp')
    contacts = TrustedContact.objects.filter(user=request.user)
    return render(request, 'dashboard.html', {
        'alerts': alerts,
        'contacts': contacts
    })

@login_required
def add_contact(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")

        TrustedContact.objects.create(
            user=request.user,
            name=name,
            email=email,
            phone=phone
        )
        return redirect("dashboard")
    
    
# Delete Contact
@login_required
def delete_contact(request, contact_id):
    contact = TrustedContact.objects.get(id=contact_id, user=request.user)
    contact.delete()
    messages.success(request, 'Contact deleted.')
    return redirect('manage_contacts')