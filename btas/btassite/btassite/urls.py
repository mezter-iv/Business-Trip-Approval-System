"""
URL configuration for btassite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from blog import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('business_trip/<int:trip_id>/comment/', views.create_comment, name="add_comment"),
    path('business_trip/<int:trip_id>/status/', views.status_change, name="status_change"),
    path('business_trip/<int:trip_id>/delete/', views.delete_trip, name="delete_trip"),
    path('business_trip/<int:trip_id>/edit/', views.edit_trip, name="edit_trip"),
    path('business_trip/new/', views.create_trip, name="create_trip"),
    path("business_trip/<int:trip_id>/", views.trip_detail, name="trip_detail"),
    path('trip_purposes/<int:purpose_id>/', views.trip_list, name="trips_by_purpose"),
    
    path("api/business_trips/<int:trip_id>/similar/", views.api_similar_status_trips, name="api_similar_status_trips"),
    path("api/business_trips/search/", views.api_search_trips, name="api_search_trips"),
    path("api/business_trips/recent/", views.api_get_recent, name="api_get_recent"),
    path("api/business_trips/random/", views.api_random_trip, name="api_random_trip"),
    path("api/business_trips/filter/", views.api_filters_trips, name="api_filter_trips"),
    path("api/business_trips/amount_and_status/", views.api_get_amount_and_status, name="api_get_amount_and_status"),
    path("api/business_trips/<int:trip_id>/status", views.api_update_trip_status_history, name="api_update_trip_status_history"),
    path("api/business_trips/<int:trip_id>/history", views.api_trip_status_history, name="api_trip_status_history"),
    path("api/business_trips/<int:trip_id>/comments/add", views.api_add_trip_comments, name="api_add_trip_comments"),
    path("api/business_trips/<int:trip_id>/comments", views.api_trip_comments, name="api_trip_comments"),
    path("api/business_trips/<int:trip_id>/delete", views.api_delete_trip, name="api_delete_trip"),
    path("api/business_trips/<int:trip_id>/update", views.api_update_trip, name="api_update_trip"),
    path("api/business_trips/<int:trip_id>/partial_update", views.api_partial_update_trip, name="api_partial_update_trip"),
    path("api/business_trips/<int:trip_id>/detail", views.api_detail_trip, name="api_detail_trip"),
    path("api/business_trips/create", views.api_create_trip, name="api_create_trip"),
    path("api/business_trips/", views.api_trip_list, name="api_business_trips"),
    
    
    path('trip_purposes/', views.trip_purposes, name="trip_purposes"),
    path("seed_data/", views.seed_data, name="seed_data"),
    path("business_trip/", views.business_trip, name="business_trip"),
    path("", views.main, name="main"),
    path("<path:rest>", views.error_404, name="error_404")
]
