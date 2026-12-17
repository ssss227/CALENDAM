from rest_framework import serializers

from accounts.models import User

from .models import Student


class StudentUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name")


class StudentSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
    )
    user_details = StudentUserSerializer(source="user", read_only=True)

    class Meta:
        model = Student
        fields = (
            "id",
            "user",
            "user_details",
            "student_number",
            "study_program",
            "faculty",
            "exam_information",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "user_details", "created_at", "updated_at")

    def validate_user(self, user):
        if user.role != User.Role.STUDENT:
            raise serializers.ValidationError("The linked account must have the STUDENT role.")
        if self.instance is not None and user.pk != self.instance.user_id:
            raise serializers.ValidationError("A student profile cannot be reassigned to another user.")
        if Student.objects.filter(user=user).exclude(pk=getattr(self.instance, "pk", None)).exists():
            raise serializers.ValidationError("This user already has a student profile.")
        return user
