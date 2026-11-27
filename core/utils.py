from django.core.mail import send_mail

def send_sos_email(contact_email, username, message, latitude, longitude):
    subject = f"SOS Alert from {username}"
    location_link = f"https://www.google.com/maps?q={latitude},{longitude}"
    body = f"""
    Emergency alert from {username}!

    Message: {message or 'No message provided.'}
    Location: {location_link}

    Please respond immediately.
    """
    send_mail(
        subject,
        body,
        'purushotthamtp@gmail.com',  # Must match EMAIL_HOST_USER
        [contact_email],
        fail_silently=False,
    )


from twilio.rest import Client
from django.conf import settings

def send_sos_sms(contact_phone, username, message, latitude, longitude):
    client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    location_link = f"https://www.google.com/maps?q={latitude},{longitude}"
    body = f"🚨 SOS from {username}!\nMessage: {message or 'No message'}\nLocation: {location_link}"

    client.messages.create(
        body=body,
        from_=settings.TWILIO_PHONE_NUMBER,
        to=contact_phone
    )