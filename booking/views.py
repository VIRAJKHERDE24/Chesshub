import razorpay
import hmac
import hashlib
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import Booking, Payment
from .serializer import BookingSerializer
from planandtournament.models import Tournament,Plan


# initialize razorpay client once at top
client = razorpay.Client(
    auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
)


# ═══════════════════════════════════════
#           BOOKING VIEWS
# ═══════════════════════════════════════


# ── Book a Tournament ──
# POST /api/bookings/book/
class BookTournamentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        tournament_id = request.data.get('tournament_id')
        plan_id       = request.data.get('plan_id')

        # check both fields are provided
        if not tournament_id or not plan_id:
            return Response(
                {'error': 'tournament_id and plan_id are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # check tournament exists and is active
        try:
            tournament = Tournament.objects.get(id=tournament_id, is_active=True)
        except Tournament.DoesNotExist:
            return Response(
                {'error': 'Tournament not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # check plan exists and is active
        try:
            plan = Plan.objects.get(id=plan_id, is_active=True)
        except Plan.DoesNotExist:
            return Response(
                {'error': 'Plan not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # check if tournament is full
        if tournament.is_full():
            return Response(
                {'error': 'Sorry, no slots available for this tournament'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # check if user already booked this tournament
        already_booked = Booking.objects.filter(
            user=request.user,
            tournament=tournament,
            status__in=['pending', 'booked']
        ).exists()

        if already_booked:
            return Response(
                {'error': 'You have already booked this tournament slot'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # create the booking
        booking = Booking.objects.create(
            user=request.user,
            tournament=tournament,
            plan=plan,
            status='pending'
        )

        # increase booked slot count
        tournament.booked_slots += 1
        tournament.save()

        serializer = BookingSerializer(booking)
        return Response({
            'message':    'Tournament booked! Proceed to payment.',
            'booking':    serializer.data,
            'booking_id': booking.id,
        }, status=status.HTTP_201_CREATED)


# ── Get My Bookings ──
# GET /api/bookings/
class MyBookingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        bookings = Booking.objects.filter(
            user=request.user
        ).order_by('-created_at')

        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data)


# ── Get Single Booking Detail ──
# GET /api/bookings/<booking_id>/
class BookingDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, booking_id):
        try:
            booking = Booking.objects.get(
                id=booking_id,
                user=request.user   # user can only see their own bookings
            )
        except Booking.DoesNotExist:
            return Response(
                {'error': 'Booking not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = BookingSerializer(booking)
        return Response(serializer.data)


# ── Reschedule a Booking ──
# PATCH /api/bookings/<booking_id>/reschedule/
class RescheduleBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, booking_id):
        try:
            booking = Booking.objects.get(
                id=booking_id,
                user=request.user
            )
        except Booking.DoesNotExist:
            return Response(
                {'error': 'Booking not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # cannot reschedule cancelled booking
        if booking.status == 'cancelled':
            return Response(
                {'error': 'Cannot reschedule a cancelled booking'},
                status=status.HTTP_400_BAD_REQUEST
            )

        new_date = request.data.get('rescheduled_date')

        if not new_date:
            return Response(
                {'error': 'rescheduled_date is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking.rescheduled_date = new_date
        booking.status           = 'rescheduled'
        booking.save()

        serializer = BookingSerializer(booking)
        return Response({
            'message': 'Booking rescheduled successfully ✅',
            'booking': serializer.data
        })


# ── Cancel a Booking ──
# DELETE /api/bookings/<booking_id>/cancel/
class CancelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, booking_id):
        try:
            booking = Booking.objects.get(
                id=booking_id,
                user=request.user
            )
        except Booking.DoesNotExist:
            return Response(
                {'error': 'Booking not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # already cancelled
        if booking.status == 'cancelled':
            return Response(
                {'error': 'Booking is already cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # free up the slot in tournament
        tournament = booking.tournament
        if tournament.booked_slots > 0:
            tournament.booked_slots -= 1
            tournament.save()

        booking.status = 'cancelled'
        booking.save()

        return Response(
            {'message': 'Booking cancelled successfully ✅'},
            status=status.HTTP_200_OK
        )


# ── Dashboard Stats ──
# GET /api/bookings/stats/
class BookingStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_bookings = Booking.objects.filter(user=request.user)

        stats = {
            'total_slots':     user_bookings.count(),
            'active_slots':    user_bookings.filter(status='booked').count(),
            'rescheduled':     user_bookings.filter(status='rescheduled').count(),
            'cancelled':       user_bookings.filter(status='cancelled').count(),
        }
        return Response(stats)


# ═══════════════════════════════════════
#           PAYMENT VIEWS
# ═══════════════════════════════════════


# ── Step 1: Create Razorpay Order ──
# POST /api/payment/create/<booking_id>/
class CreatePaymentOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, booking_id):
        try:
            booking = Booking.objects.get(
                id=booking_id,
                user=request.user,
                status='pending'
            )
        except Booking.DoesNotExist:
            return Response(
                {'error': 'Booking not found or already paid'},
                status=status.HTTP_404_NOT_FOUND
            )

        # amount must be in paise (₹300 = 30000 paise)
        amount_in_paise = int(booking.plan.price * 100)

        # create order on razorpay servers
        razorpay_order = client.order.create({
            'amount':   amount_in_paise,
            'currency': 'INR',
            'receipt':  f'booking_{booking.id}',
            'notes': {
                'booking_id': booking.id,
                'user_id':    request.user.id,
                'plan':       booking.plan.name,
            }
        })

        # save payment record in DB
        Payment.objects.create(
            user=request.user,
            booking=booking,
            razorpay_order_id=razorpay_order['id'],
            amount=booking.plan.price,
            status='created'
        )

        # send to React to open Razorpay popup
        return Response({
            'order_id':   razorpay_order['id'],
            'amount':     amount_in_paise,
            'currency':   'INR',
            'key_id':     settings.RAZORPAY_KEY_ID,
            'booking_id': booking.id,
            'user_name':  request.user.username,
            'user_email': request.user.email,
        })


# ── Step 2: Verify Payment ──
# POST /api/payment/verify/
class VerifyPaymentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        razorpay_order_id   = request.data.get('razorpay_order_id')
        razorpay_payment_id = request.data.get('razorpay_payment_id')
        razorpay_signature  = request.data.get('razorpay_signature')

        # all 3 are required
        if not all([razorpay_order_id, razorpay_payment_id, razorpay_signature]):
            return Response(
                {'error': 'Missing payment details'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # find the payment record
        try:
            payment = Payment.objects.get(
                razorpay_order_id=razorpay_order_id,
                user=request.user
            )
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Payment record not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # verify signature — proves payment is genuine
        try:
            message = f"{razorpay_order_id}|{razorpay_payment_id}"
            generated_signature = hmac.new(
                settings.RAZORPAY_KEY_SECRET.encode(),
                message.encode(),
                hashlib.sha256
            ).hexdigest()

            signature_valid = hmac.compare_digest(
                generated_signature,
                razorpay_signature
            )
        except Exception:
            signature_valid = False

        if not signature_valid:
            # payment is fake or tampered
            payment.status = 'failed'
            payment.save()
            return Response(
                {'error': 'Payment verification failed'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # payment is genuine ✅
        payment.razorpay_payment_id = razorpay_payment_id
        payment.razorpay_signature  = razorpay_signature
        payment.status              = 'success'
        payment.save()

        # update booking to booked
        booking        = payment.booking
        booking.status = 'booked'
        booking.save()

        return Response({
            'message':    'Payment successful! Slot confirmed ✅',
            'booking_id': booking.id,
            'status':     'booked',
            'plan':       booking.plan.name,
            'date':       str(booking.tournament.date),
        })


# ── Payment Failed ──
# POST /api/payment/failed/
class PaymentFailedView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        order_id = request.data.get('razorpay_order_id')

        try:
            payment        = Payment.objects.get(
                razorpay_order_id=order_id,
                user=request.user
            )
            payment.status = 'failed'
            payment.save()
        except Payment.DoesNotExist:
            pass

        return Response(
            {'message': 'Payment marked as failed'},
            status=status.HTTP_200_OK
        )
