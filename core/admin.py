from django.contrib import admin
from .models import TrustedContact, SOSAlert

admin.site.register(TrustedContact)
@admin.register(SOSAlert)
class SOSAlertAdmin(admin.ModelAdmin):
    list_display = ('user', 'timestamp', 'latitude', 'longitude', 'message')
    search_fields = ('user__username', 'message')
    list_filter = ('timestamp',)