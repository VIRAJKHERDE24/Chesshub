from django.urls import path
from .views import *


urlpatterns = [

    # ── Booking URLs ──
    path('bookings/book/',                          BookTournamentView.as_view(),    name='book-tournament'),
    path('bookings/',                               MyBookingsView.as_view(),         name='my-bookings'),
    path('bookings/<int:booking_id>/',              BookingDetailView.as_view(),      name='booking-detail'),
    path('bookings/<int:booking_id>/reschedule/',   RescheduleBookingView.as_view(),  name='reschedule-booking'),
    path('bookings/<int:booking_id>/cancel/',       CancelBookingView.as_view(),      name='cancel-booking'),
    path('bookings/stats/',                         BookingStatsView.as_view(),       name='booking-stats'),

    # ── Payment URLs ──
    path('payment/create/<int:booking_id>/',        CreatePaymentOrderView.as_view(), name='create-payment'),
    path('payment/verify/',                         VerifyPaymentView.as_view(),      name='verify-payment'),
    path('payment/failed/',                         PaymentFailedView.as_view(),      name='payment-failed'),
]