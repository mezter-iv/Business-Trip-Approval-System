from .models import BusinessTrip, TripPurpose, Comment, StatusHistory
from rest_framework import serializers

class BusinessTripSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessTrip
        fields = ["id", "purpose", "description", "destination", "start_date", "end_date", "urgency", "status", "contact", "creation_date"]
    
class TripPurposeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TripPurpose
        fields = ["id", "name", "description"]
    
class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ["id", "request", "text", "date"]
        
class StatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusHistory
        fields = ["id", "request", "past_status", "new_status", "date"]