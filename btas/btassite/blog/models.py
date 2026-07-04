from datetime import timedelta, timezone

from django.db import models
from django.http import HttpResponse

# Create your models here.

class TripPurpose(models.Model):
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class BusinessTrip(models.Model):
    class Urgency(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
    purpose = models.ForeignKey(
        TripPurpose,
        on_delete=models.CASCADE,
        related_name="purposes"
    )
    description = models.TextField()
    destination = models.CharField(max_length=100)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    urgency = models.CharField(max_length=10, choices=Urgency.choices, default=Urgency.LOW)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    contact = models.CharField(max_length=100)
    creation_date = models.DateTimeField()
    is_deleted = models.BooleanField(default=False)
    
    def __str__(self):
        return f"""
            {self.id} \n 
            {self.purpose} \n 
            {self.destination} \n 
            {self.description} \n 
            {self.status} \n 
            {self.urgency} \n 
            {self.start_date} \n 
            {self.end_date} \n 
            {self.status} \n 
            {self.contact} \n 
            {self.creation_date}
    """
    
class Comment(models.Model):
    request = models.ForeignKey(
        BusinessTrip, 
        on_delete=models.CASCADE,
        related_name="comments")
    text = models.TextField()
    date = models.DateTimeField()
    
    def __str__(self):
        return f"""
            {self.id} \n 
            {self.request} \n 
            {self.text} \n 
            {self.date}
        """
        
class StatusHistory(models.Model):
    request = models.ForeignKey(
        BusinessTrip, 
        on_delete=models.CASCADE,
        related_name="status_history")
    past_status = models.CharField(max_length=100)
    new_status = models.CharField(max_length=100)
    date = models.DateTimeField()
    
    def __str__(self):
        return f"""
            {self.id} \n 
            {self.request} \n 
            {self.past_status} \n 
            {self.new_status} \n 
            {self.date}
        """    
