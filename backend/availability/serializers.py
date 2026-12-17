from rest_framework import serializers

from .models import Availability


class AvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Availability
        fields = ("id", "user", "starts_at", "ends_at", "description")
        read_only_fields = ("id", "user")

    def validate(self, attrs):
        starts_at = attrs.get("starts_at", getattr(self.instance, "starts_at", None))
        ends_at = attrs.get("ends_at", getattr(self.instance, "ends_at", None))
        if starts_at is not None and ends_at is not None and ends_at <= starts_at:
            raise serializers.ValidationError({"ends_at": "End must be after start."})
        user = self.instance.user if self.instance else self.context["request"].user
        duplicates = Availability.objects.filter(user=user, starts_at=starts_at, ends_at=ends_at)
        if self.instance:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise serializers.ValidationError("This availability interval already exists.")
        return attrs