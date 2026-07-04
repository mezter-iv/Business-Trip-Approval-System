from django.contrib import admin

# Register your models here.
from .models import BusinessTrip, TripPurpose, Comment, StatusHistory

class BusinessTripAdmin(admin.ModelAdmin):
    list_display = ["purpose", "description", "destination", "start_date", "end_date", "urgency", "status", "contact", "creation_date"]
    search_fields = ["purpose__name", "description", "destination", "contact"]

class TripPurposeAdmin(admin.ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]

class CommentAdmin(admin.ModelAdmin):
    list_display = ["request", "text", "date"]
    search_fields = ["request__description", "text"]
    
class StatusHistoryAdmin(admin.ModelAdmin):
    list_display = ["request", "past_status", "new_status", "date"]
    search_fields = ["request__description", "past_status", "new_status"]
    
admin.site.register(BusinessTrip, BusinessTripAdmin)
admin.site.register(TripPurpose, TripPurposeAdmin)
admin.site.register(Comment, CommentAdmin)
admin.site.register(StatusHistory, StatusHistoryAdmin)
