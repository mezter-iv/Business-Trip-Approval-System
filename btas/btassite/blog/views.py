from django.shortcuts import redirect, render
from django.http import HttpResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Count, Q
from rest_framework import status

from .forms import BusinessTripForm
from .models import BusinessTrip, TripPurpose, Comment, StatusHistory
from datetime import datetime, timedelta, timezone
from .serializers import BusinessTripSerializer, TripPurposeSerializer, CommentSerializer, StatusHistorySerializer

def main(request):
    request_amount = BusinessTrip.objects.count()
    draft_amount = BusinessTrip.objects.filter(status='draft').count() 
    pending_amount = BusinessTrip.objects.filter(status='pending').count() 
    approved_amount = BusinessTrip.objects.filter(status='approved').count() 
    rejected_amount = BusinessTrip.objects.filter(status='rejected').count() 

    return render(request, "index.html", {
        "total_count": request_amount,
        "draft_count": draft_amount,
        "pending_count": pending_amount,
        "approved_count": approved_amount,
        "rejected_count": rejected_amount
    })

def business_trip(request):
    list_of_trips = BusinessTrip.objects.all()
    if request.GET.get("status"):
        list_of_trips = list_of_trips.filter(status=request.GET.get("status"))
    if request.GET.get("q"):
        list_of_trips = list_of_trips.filter(description__icontains=request.GET.get("q"))
    return render(request, "business_trip.html", {
        "trips": list_of_trips
    })
    
def trip_detail(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return render(request, "404.html", status=404)
    return render(request, "trip_detail.html", {"trip": trip})

def create_trip(request):
    if request.method == "POST":
        form = BusinessTripForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(f"business_trip/{BusinessTripForm.instance.id}/")
    return render(request, "create_trip.html", {"form": BusinessTripForm()})

def edit_trip(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return render(request, "404.html", status=404)
    if request.method == "POST":
        form = BusinessTripForm(request.POST, instance=trip)
        if form.is_valid():
            form.save()
            return redirect(f"/business_trip/{trip_id}/")
    return render(request, "create_trip.html", {"form": BusinessTripForm(instance=trip)})

def delete_trip(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return render(request, "404.html", status=404)
    if request.method == "POST":
        trip.delete()
        return redirect(f"/business_trip/")
    return render(request, "trip_confirm_delete.html", {"trip": trip})

def status_change(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return render(request, "404.html", status=404)
    if request.method == "POST":
        new_status = request.POST.get("new_status")
        if new_status in dict(BusinessTrip.Status.choices).keys():
            StatusHistory.objects.create(
                request = trip,
                past_status = trip.status,
                new_status = new_status,
                date = datetime.now(timezone.utc)
            )
            trip.status = new_status
            trip.save()
            return redirect(f"/business_trip/{trip_id}/")
    return render(request, "trip_status_form.html", {"trip": trip})

def create_comment(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return render(request, "404.html", status=404)
    if request.method == "POST":
        comment = request.POST.get("text")
        if comment:
            Comment.objects.create(
                    request = trip,
                    text = comment,
                    date = datetime.now(timezone.utc)
                )
            trip.comment = comment
            trip.save()
        return redirect(f"/business_trip/{trip_id}/")
    return render(request, "trip_comment_form.html", {"trip": trip})

def trip_purposes(request):
    purposes = TripPurpose.objects.annotate(trip_count=Count('purposes'))
    return render(request, "trip_purposes.html", {"purposes": purposes})

def trip_list(request, purpose_id):
    trips = BusinessTrip.objects.all()
    if purpose_id:
        try:
            purpose = TripPurpose.objects.get(id=purpose_id)
        except TripPurpose.DoesNotExist:
            return render(request, "404.html", status=404)
        trips = trips.filter(purpose_id=purpose_id)
    return render(request, "trip_list.html", {"trips": trips})

# Api views for BusinessTrip model

@api_view(['GET'])
def api_trip_list(request):
    trips = BusinessTrip.objects.all()
    if request.GET.get("status"):
        trips = trips.filter(status=request.GET.get("status"))
    if request.GET.get("q"):
        trips = trips.filter(description__icontains=request.GET.get("q"))
    if request.GET.get("sort"):
        trips = trips.order_by(request.GET.get("sort"))
    serializer = BusinessTripSerializer(trips, many=True)
    return Response(serializer.data)

@api_view(["POST"])
def api_create_trip(request):
    serializer = BusinessTripSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(["GET"])
def api_detail_trip(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return Response({"error": "Business trip not found."}, status=404)
    serializer = BusinessTripSerializer(trip)
    return Response(serializer.data)

@api_view(["PUT"])
def api_update_trip(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return Response({"error": "Business trip not found."}, status=404)
    serializer = BusinessTripSerializer(trip, data=request.data)
    if serializer.is_valid():
        serializer.save()
    return Response(serializer.data)

@api_view(["PATCH"])
def api_partial_update_trip(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return Response({"error": "Business trip not found."}, status=404)
    serializer = BusinessTripSerializer(trip, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
    return Response(serializer.data)

@api_view(["DELETE"])
def api_delete_trip(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return Response({"error": "Business trip not found."}, status=404)
    trip.is_deleted = True
    trip.save()
    return Response(status=status.HTTP_204_NO_CONTENT)

# Api comments, history, status

@api_view(["GET"])
def api_trip_comments(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return Response({"error": "Business trip not found."}, status=status.HTTP_404_NOT_FOUND)
    comments = Comment.objects.filter(request=trip)
    serializer = CommentSerializer(comments, many=True)
    return Response(serializer.data)

@api_view(["POST"])
def api_add_trip_comments(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return Response({"error": "Business trip not found."}, status=status.HTTP_404_NOT_FOUND)
    comment = request.data.get("text")
    if comment:
        Comment.objects.create(
            request=trip,
            text=comment,
            date=datetime.now(timezone.utc)
        )
        trip.comment = comment
        trip.save()
    comments = Comment.objects.filter(request=trip)
    serializer = CommentSerializer(comments, many=True)
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(["GET"])
def api_trip_status_history(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return Response({"error": "Business trip not found."}, status=status.HTTP_404_NOT_FOUND)
    status_history = StatusHistory.objects.filter(request=trip)
    serializer = StatusHistorySerializer(status_history, many=True)
    return Response(serializer.data)

@api_view(["PATCH"])
def api_update_trip_status_history(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return Response({"error": "Business trip not found."}, status=status.HTTP_404_NOT_FOUND)
    status = request.data.get("new_status")
    if status:
        StatusHistory.objects.create(
            request=trip,
            past_status=trip.status,
            new_status=status,
            date=datetime.now(timezone.utc)
        )
        trip.status = status
        trip.save()
    status_history = StatusHistory.objects.filter(request=trip)
    serializer = StatusHistorySerializer(status_history, many=True)
    return Response(serializer.data)

# Samples

@api_view(["GET"])
def api_search_trips(request):
    query = request.GET.get("q")
    try:
        trips = BusinessTrip.objects.filter(Q(purpose__name__icontains=query) | Q(description__icontains=query) | Q(destination__icontains=query) | Q(contact__icontains=query))
    except BusinessTrip.DoesNotExist:
        return Response({"error": "No trips found."}, status=status.HTTP_404_NOT_FOUND)
    serializer = BusinessTripSerializer(trips, many=True)
    return Response(serializer.data)

@api_view(["GET"])
def api_get_recent(request):
    recent_trips = BusinessTrip.objects.order_by("-creation_date")[:5]
    serializer = BusinessTripSerializer(recent_trips, many=True)
    return Response(serializer.data)

@api_view(["GET"])
def api_random_trip(request):
    trip = BusinessTrip.objects.order_by("?").first()
    serializer = BusinessTripSerializer(trip)
    return Response(serializer.data)

@api_view(["GET"])
def api_get_amount_and_status(request):
    request_amount = BusinessTrip.objects.count()
    draft_amount = BusinessTrip.objects.filter(status='draft').count() 
    pending_amount = BusinessTrip.objects.filter(status='pending').count() 
    approved_amount = BusinessTrip.objects.filter(status='approved').count() 
    rejected_amount = BusinessTrip.objects.filter(status='rejected').count() 

    data = {
        "total_count": request_amount,
        "draft_count": draft_amount,
        "pending_count": pending_amount,
        "approved_count": approved_amount,
        "rejected_count": rejected_amount
    }
    return Response(data)

@api_view(["GET"])
def api_filters_trips(request):
    statuses = BusinessTrip.objects.values_list('status', flat=True).distinct()
    destinations = BusinessTrip.objects.values_list('destination', flat=True).distinct()
    purposes = BusinessTrip.objects.values_list('purpose__name', flat=True).distinct()
    urgencies = BusinessTrip.objects.values_list('urgency', flat=True).distinct()

    data = {
        "statuses": statuses,
        "destinations": destinations,
        "purposes": purposes,
        "urgencies": urgencies
    }
    return Response(data)

@api_view(["GET"])
def api_similar_status_trips(request, trip_id):
    try:
        trip = BusinessTrip.objects.get(id=trip_id)
    except BusinessTrip.DoesNotExist:
        return Response({"error": "Business trip not found."}, status=status.HTTP_404_NOT_FOUND)
    similar_trips = BusinessTrip.objects.filter(status=trip.status).exclude(id=trip_id)
    serializer = BusinessTripSerializer(similar_trips, many=True)
    return Response(serializer.data)

def error_404(request, rest):
    return render(request, "404.html", status=404)

def seed_data(request):
    # now = datetime.now()
 
    # # ---------------------------------------------------------
    # # Trip purposes (6 categories)
    # # ---------------------------------------------------------
    # conference = TripPurpose.objects.create(name="Conference")
    # client_meeting = TripPurpose.objects.create(name="Client meeting")
    # training = TripPurpose.objects.create(name="Training")
    # site_visit = TripPurpose.objects.create(name="Site visit")
    # trade_show = TripPurpose.objects.create(name="Trade show")
    # negotiation = TripPurpose.objects.create(name="Contract negotiation")
 
    # # ---------------------------------------------------------
    # # Business trips (10 requests, covering all statuses
    # # and all urgency levels multiple times)
    # # ---------------------------------------------------------
    # trip1 = BusinessTrip.objects.create(
    #     purpose=conference,
    #     description="Attending the annual industry conference.",
    #     destination="Warsaw",
    #     start_date=now + timedelta(days=10),
    #     end_date=now + timedelta(days=13),
    #     urgency=BusinessTrip.Urgency.LOW,
    #     status=BusinessTrip.Status.DRAFT,
    #     contact="Olena Petrenko",
    #     creation_date=now - timedelta(days=2),
    # )
 
    # trip2 = BusinessTrip.objects.create(
    #     purpose=client_meeting,
    #     description="Meeting with client to finalize contract terms.",
    #     destination="Berlin",
    #     start_date=now + timedelta(days=5),
    #     end_date=now + timedelta(days=6),
    #     urgency=BusinessTrip.Urgency.MEDIUM,
    #     status=BusinessTrip.Status.PENDING,
    #     contact="John Smith",
    #     creation_date=now - timedelta(days=4),
    # )
 
    # trip3 = BusinessTrip.objects.create(
    #     purpose=training,
    #     description="On-site technical training for the new system.",
    #     destination="Prague",
    #     start_date=now + timedelta(days=1),
    #     end_date=now + timedelta(days=3),
    #     urgency=BusinessTrip.Urgency.HIGH,
    #     status=BusinessTrip.Status.APPROVED,
    #     contact="Marta Kowalski",
    #     creation_date=now - timedelta(days=6),
    # )
 
    # trip4 = BusinessTrip.objects.create(
    #     purpose=conference,
    #     description="Trade show booth and networking.",
    #     destination="Vienna",
    #     start_date=now + timedelta(days=20),
    #     end_date=now + timedelta(days=22),
    #     urgency=BusinessTrip.Urgency.MEDIUM,
    #     status=BusinessTrip.Status.REJECTED,
    #     contact="David Müller",
    #     creation_date=now - timedelta(days=8),
    # )
 
    # trip5 = BusinessTrip.objects.create(
    #     purpose=client_meeting,
    #     description="Urgent client escalation meeting.",
    #     destination="Amsterdam",
    #     start_date=now + timedelta(days=2),
    #     end_date=now + timedelta(days=2),
    #     urgency=BusinessTrip.Urgency.HIGH,
    #     status=BusinessTrip.Status.PENDING,
    #     contact="Anna Novak",
    #     creation_date=now - timedelta(days=1),
    # )
 
    # trip6 = BusinessTrip.objects.create(
    #     purpose=site_visit,
    #     description="Inspection of the regional office and facilities.",
    #     destination="Krakow",
    #     start_date=now + timedelta(days=15),
    #     end_date=now + timedelta(days=17),
    #     urgency=BusinessTrip.Urgency.LOW,
    #     status=BusinessTrip.Status.DRAFT,
    #     contact="Ivan Kravets",
    #     creation_date=now - timedelta(days=3),
    # )
 
    # trip7 = BusinessTrip.objects.create(
    #     purpose=trade_show,
    #     description="Company booth at the international trade show.",
    #     destination="Paris",
    #     start_date=now + timedelta(days=25),
    #     end_date=now + timedelta(days=28),
    #     urgency=BusinessTrip.Urgency.MEDIUM,
    #     status=BusinessTrip.Status.PENDING,
    #     contact="Sofia Rossi",
    #     creation_date=now - timedelta(days=5),
    # )
 
    # trip8 = BusinessTrip.objects.create(
    #     purpose=negotiation,
    #     description="Negotiating terms for the upcoming contract.",
    #     destination="Lisbon",
    #     start_date=now + timedelta(days=7),
    #     end_date=now + timedelta(days=8),
    #     urgency=BusinessTrip.Urgency.HIGH,
    #     status=BusinessTrip.Status.APPROVED,
    #     contact="Carlos Mendes",
    #     creation_date=now - timedelta(days=9),
    # )
 
    # trip9 = BusinessTrip.objects.create(
    #     purpose=training,
    #     description="Refresher training for the support team.",
    #     destination="London",
    #     start_date=now + timedelta(days=12),
    #     end_date=now + timedelta(days=14),
    #     urgency=BusinessTrip.Urgency.LOW,
    #     status=BusinessTrip.Status.REJECTED,
    #     contact="Emily Turner",
    #     creation_date=now - timedelta(days=10),
    # )
 
    # trip10 = BusinessTrip.objects.create(
    #     purpose=site_visit,
    #     description="Follow-up visit to check equipment installation.",
    #     destination="Kyiv",
    #     start_date=now + timedelta(days=3),
    #     end_date=now + timedelta(days=4),
    #     urgency=BusinessTrip.Urgency.MEDIUM,
    #     status=BusinessTrip.Status.APPROVED,
    #     contact="Oksana Bondar",
    #     creation_date=now - timedelta(days=7),
    # )
 
    # # ---------------------------------------------------------
    # # Comments (4)
    # # ---------------------------------------------------------
    # Comment.objects.create(
    #     request=trip2,
    #     text="Budget approved by finance.",
    #     date=now - timedelta(days=3),
    # )
 
    # Comment.objects.create(
    #     request=trip3,
    #     text="Manager signed off on the training request.",
    #     date=now - timedelta(days=5),
    # )
 
    # Comment.objects.create(
    #     request=trip7,
    #     text="Waiting for booth design confirmation.",
    #     date=now - timedelta(days=4),
    # )
 
    # Comment.objects.create(
    #     request=trip8,
    #     text="Legal team reviewing the draft contract.",
    #     date=now - timedelta(days=8),
    # )
 
    # # ---------------------------------------------------------
    # # Status history (4)
    # # ---------------------------------------------------------
    # StatusHistory.objects.create(
    #     request=trip3,
    #     past_status=BusinessTrip.Status.PENDING,
    #     new_status=BusinessTrip.Status.APPROVED,
    #     date=now - timedelta(days=4),
    # )
 
    # StatusHistory.objects.create(
    #     request=trip4,
    #     past_status=BusinessTrip.Status.PENDING,
    #     new_status=BusinessTrip.Status.REJECTED,
    #     date=now - timedelta(days=6),
    # )
 
    # StatusHistory.objects.create(
    #     request=trip8,
    #     past_status=BusinessTrip.Status.PENDING,
    #     new_status=BusinessTrip.Status.APPROVED,
    #     date=now - timedelta(days=7),
    # )
 
    # StatusHistory.objects.create(
    #     request=trip9,
    #     past_status=BusinessTrip.Status.PENDING,
    #     new_status=BusinessTrip.Status.REJECTED,
    #     date=now - timedelta(days=9),
    # )
 
    return HttpResponse("Database seeded successfully with 10 trips, 6 purposes, 4 comments, and 4 status history entries.")
    