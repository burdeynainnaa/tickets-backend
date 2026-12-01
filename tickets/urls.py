from django.urls import path

from .views import TicketListView, TicketQRView, TicketVerifyView, TicketPDFView

urlpatterns = [
    path("tickets/my/", TicketListView.as_view(), name="my-tickets"),
    path("tickets/<int:id>/qr/", TicketQRView.as_view(), name="ticket-qr"),
    path("tickets/<int:id>/pdf/", TicketPDFView.as_view(), name="ticket-pdf"),
    path("tickets/verify/", TicketVerifyView.as_view(), name="ticket-verify"),
]



