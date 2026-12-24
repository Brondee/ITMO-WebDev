from djoser.serializers import UserSerializer
from django.contrib.auth import get_user_model


class CurrentUserSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        model = get_user_model()
        fields = ["id", "username", "email", "is_staff"]
        read_only_fields = ["id", "username", "is_staff"]
