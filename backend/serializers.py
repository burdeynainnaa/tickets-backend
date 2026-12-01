import logging

from django.utils import timezone
from rest_framework import serializers

from .models import Artist, Category, Event, EventSeat, Hall, Venue

logger = logging.getLogger(__name__)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class EventForSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ["id", "title", "date", "price"]


class ArtistSerializer(serializers.ModelSerializer):
    events = EventForSerializer(many=True, read_only=True)

    class Meta:
        model = Artist
        fields = ["id", "name", "description", "events"]


class VenueSerializer(serializers.ModelSerializer):
    events = EventForSerializer(many=True, read_only=True)

    class Meta:
        model = Venue
        fields = ["id", "name", "description", "city", "address", "events"]


class EventSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    artist = ArtistSerializer(read_only=True)
    venue = VenueSerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category", write_only=True
    )
    artist_id = serializers.PrimaryKeyRelatedField(
        queryset=Artist.objects.all(), source="artist", write_only=True
    )
    venue_id = serializers.PrimaryKeyRelatedField(
        queryset=Venue.objects.all(), source="venue", write_only=True
    )
    hall_id = serializers.PrimaryKeyRelatedField(
        queryset=Hall.objects.all(),
        source="hall",
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "description",
            "price",
            "date",
            "category",
            "artist",
            "venue",
            "hall",
            "category_id",
            "artist_id",
            "venue_id",
            "hall_id",
        ]

    def validate_price(self, value):
        if value < 0:
            logger.warning("Валідація події: від'ємна ціна")
            raise serializers.ValidationError("Ціна не може бути від'ємною")
        return value

    def validate_date(self, value):
        if value < timezone.now():
            logger.warning("Валідація події: дата в минулому")
            raise serializers.ValidationError("Не можна додавати минувші події")
        return value


class EventSeatSerializer(serializers.ModelSerializer):
    row = serializers.IntegerField(source="seat.row", read_only=True)
    number = serializers.IntegerField(source="seat.number", read_only=True)
    sector = serializers.CharField(source="seat.sector", read_only=True)
    x = serializers.IntegerField(source="seat.x", read_only=True)
    y = serializers.IntegerField(source="seat.y", read_only=True)
    category = serializers.CharField(source="seat.category", read_only=True)
    is_available = serializers.SerializerMethodField()

    class Meta:
        model = EventSeat
        fields = [
            "id",
            "sector",
            "row",
            "number",
            "x",
            "y",
            "category",
            "price",
            "status",
            "is_available",
        ]

    def get_is_available(self, obj):
        return obj.is_available()


class HallLayoutSerializer(serializers.ModelSerializer):
    seats = serializers.SerializerMethodField()

    class Meta:
        model = Hall
        fields = ["id", "name", "width", "height", "stage_label", "seats"]

    def get_seats(self, obj):
        event = self.context.get("event")
        if not event:
            return []
        event_seats = (
            event.event_seats.select_related("seat")
            .order_by("seat__y", "seat__x")
            .all()
        )
        return EventSeatSerializer(event_seats, many=True).data
