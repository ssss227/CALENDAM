from rest_framework.permissions import IsAuthenticated


class RolePermission(IsAuthenticated):
    role = None

    def has_permission(self, request, view):
        return (
            super().has_permission(request, view)
            and getattr(request.user, "role", None) == self.role
        )


class IsAdmin(RolePermission):
    role = "ADMIN"


class IsStudent(RolePermission):
    role = "STUDENT"


class IsSupervisor(RolePermission):
    role = "PROMOTER"


# Backwards-compatible permission name; the role value remains PROMOTER.
IsPromoter = IsSupervisor


class IsReviewer(RolePermission):
    role = "REVIEWER"


class IsHeadOfExamTeam(RolePermission):
    role = "HEAD_OF_EXAM_TEAM"


class IsOwnerOrAdmin(IsAuthenticated):
    owner_field = "user"

    def has_object_permission(self, request, view, obj):
        if getattr(request.user, "role", None) == "ADMIN":
            return True

        owner = getattr(obj, self.owner_field, None)
        return owner == request.user
