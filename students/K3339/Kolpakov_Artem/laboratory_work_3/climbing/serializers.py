from drf_spectacular.utils import extend_schema_field
from django.db import transaction
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from .models import Ascent, AscentParticipant, Climber, Club, Mountain


class ClubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = "__all__"


class ClimberSerializer(serializers.ModelSerializer):
    club_name = serializers.CharField(source="club.name", read_only=True, default=None)

    class Meta:
        model = Climber
        fields = ["id", "club", "club_name", "full_name", "address"]


class MountainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mountain
        fields = "__all__"


class AscentParticipantSerializer(serializers.ModelSerializer):
    climber_name = serializers.CharField(source="climber.full_name", read_only=True)

    class Meta:
        model = AscentParticipant
        fields = [
            "id", "ascent", "climber", "climber_name", "is_successful",
            "incident_type", "incident_details",
        ]
        validators = [UniqueTogetherValidator(
            queryset=AscentParticipant.objects.all(), fields=["ascent", "climber"],
            message="Альпинист уже включён в эту группу.",
        )]


class ParticipantIdsField(serializers.ManyRelatedField):
    def get_value(self, dictionary):
        # В HTML/multipart DRF иначе превращает отсутствующее поле в [].
        if self.field_name not in dictionary:
            return serializers.empty
        return super().get_value(dictionary)


class AscentSerializer(serializers.ModelSerializer):
    participant_ids = ParticipantIdsField(
        child_relation=serializers.PrimaryKeyRelatedField(queryset=Climber.objects.all()),
        write_only=True, required=False, allow_empty=False,
    )
    mountain_name = serializers.CharField(source="mountain.name", read_only=True)
    participants = AscentParticipantSerializer(many=True, read_only=True)
    climbers = ClimberSerializer(many=True, read_only=True)
    planned_duration_hours = serializers.SerializerMethodField()
    actual_duration_hours = serializers.SerializerMethodField()

    class Meta:
        model = Ascent
        fields = [
            "id", "mountain", "mountain_name", "route_description",
            "planned_start_at", "planned_end_at", "actual_start_at", "actual_end_at",
            "group_success", "group_notes", "participants", "climbers",
            "planned_duration_hours", "actual_duration_hours",
            "participant_ids",
        ]

    def validate_participant_ids(self, value):
        if len({climber.pk for climber in value}) != len(value):
            raise serializers.ValidationError("Участники группы не должны повторяться.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        members = validated_data.pop("participant_ids", [])
        ascent = super().create(validated_data)
        AscentParticipant.objects.bulk_create([
            AscentParticipant(ascent=ascent, climber=climber) for climber in members
        ])
        return ascent

    @transaction.atomic
    def update(self, instance, validated_data):
        members = validated_data.pop("participant_ids", None)
        # Планирование и запись итогов сериализуются на одной строке восхождения.
        Ascent.objects.select_for_update().get(pk=instance.pk)
        instance = super().update(instance, validated_data)
        if members is not None:
            ids = {climber.pk for climber in members}
            instance.participants.exclude(climber_id__in=ids).delete()
            existing = set(instance.participants.values_list("climber_id", flat=True))
            AscentParticipant.objects.bulk_create([
                AscentParticipant(ascent=instance, climber_id=pk) for pk in ids - existing
            ])
        return instance

    def get_planned_duration_hours(self, obj) -> float:
        return (obj.planned_end_at - obj.planned_start_at).total_seconds() / 3600

    @extend_schema_field(serializers.FloatField(allow_null=True))
    def get_actual_duration_hours(self, obj):
        if obj.actual_start_at is None or obj.actual_end_at is None:
            return None
        return (obj.actual_end_at - obj.actual_start_at).total_seconds() / 3600

    def validate(self, attrs):
        # При PATCH отсутствующие поля берём из существующей записи.
        planned_start = attrs.get("planned_start_at", getattr(self.instance, "planned_start_at", None))
        planned_end = attrs.get("planned_end_at", getattr(self.instance, "planned_end_at", None))
        actual_start = attrs.get("actual_start_at", getattr(self.instance, "actual_start_at", None))
        actual_end = attrs.get("actual_end_at", getattr(self.instance, "actual_end_at", None))

        if planned_start and planned_end and planned_end <= planned_start:
            raise serializers.ValidationError({"planned_end_at": "Окончание должно быть позже начала."})
        if actual_end and not actual_start:
            raise serializers.ValidationError({"actual_start_at": "Укажите фактическое начало."})
        if actual_start and actual_end and actual_end < actual_start:
            raise serializers.ValidationError({"actual_end_at": "Окончание не может быть раньше начала."})
        return attrs


class ParticipantResultSerializer(serializers.Serializer):
    id = serializers.IntegerField(min_value=1)
    is_successful = serializers.BooleanField()
    incident_type = serializers.CharField(max_length=100, allow_blank=True, default="")
    incident_details = serializers.CharField(allow_blank=True, default="")

    def validate(self, attrs):
        if attrs["incident_type"] and not attrs["incident_details"].strip():
            raise serializers.ValidationError({"incident_details": "Опишите происшествие."})
        if attrs["incident_details"] and not attrs["incident_type"].strip():
            raise serializers.ValidationError({"incident_type": "Укажите вид происшествия."})
        return attrs


class AscentCompletionSerializer(serializers.Serializer):
    actual_start_at = serializers.DateTimeField()
    actual_end_at = serializers.DateTimeField()
    group_success = serializers.BooleanField()
    group_notes = serializers.CharField(allow_blank=True, default="")
    participants = ParticipantResultSerializer(many=True, allow_empty=False)

    def validate(self, attrs):
        if attrs["actual_end_at"] < attrs["actual_start_at"]:
            raise serializers.ValidationError({"actual_end_at": "Окончание не может быть раньше начала."})
        ids = [row["id"] for row in attrs["participants"]]
        expected = set(self.context["ascent"].participants.values_list("id", flat=True))
        if len(ids) != len(set(ids)) or set(ids) != expected:
            raise serializers.ValidationError({"participants": "Укажите результаты всех участников этой группы ровно один раз."})
        if any(row["incident_type"] for row in attrs["participants"]) and not attrs["group_notes"].strip():
            raise serializers.ValidationError({"group_notes": "Добавьте подробности происшествия в пояснение о группе."})
        return attrs


class PeriodSerializer(serializers.Serializer):
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs["date_to"] < attrs["date_from"]:
            raise serializers.ValidationError("date_to не может быть раньше date_from.")
        return attrs


class MountainCountSerializer(MountainSerializer):
    climbers_count = serializers.IntegerField(read_only=True)

    class Meta(MountainSerializer.Meta):
        fields = ["id", "name", "elevation_m", "country", "region", "climbers_count"]


class ClimberMountainCountSerializer(serializers.Serializer):
    climber_id = serializers.IntegerField()
    climber_name = serializers.CharField()
    mountain_id = serializers.IntegerField()
    mountain_name = serializers.CharField()
    ascents_count = serializers.IntegerField()


class AscentReportGroupSerializer(serializers.ModelSerializer):
    participants_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Ascent
        fields = [
            "id", "route_description", "planned_start_at", "planned_end_at",
            "actual_start_at", "actual_end_at", "group_success", "group_notes",
            "participants_count",
        ]


class MountainReportSerializer(serializers.Serializer):
    mountain = MountainSerializer()
    groups = AscentReportGroupSerializer(many=True)


class AscentReportSerializer(PeriodSerializer):
    mountains = MountainReportSerializer(many=True)
    total_groups = serializers.IntegerField()
    total_participants = serializers.IntegerField()
    unique_climbers = serializers.IntegerField()
