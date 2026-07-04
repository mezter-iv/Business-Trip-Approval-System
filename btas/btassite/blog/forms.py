from django import forms
from .models import BusinessTrip, TripPurpose, Comment, StatusHistory

class BusinessTripForm(forms.ModelForm):
    class Meta():
        model = BusinessTrip
        fields = ["purpose", "description", "destination", "start_date", "end_date", "urgency", "status", "contact", "creation_date"]
        widgets = {
            "start_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "end_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "creation_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
