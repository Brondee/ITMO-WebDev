from django.db.models import Count, F, Prefetch, Q
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.db.models.deletion import ProtectedError
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiExample, OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Ascent, AscentParticipant, Climber, Club, Mountain
from .permissions import IsAdminOrReadOnly
from .queries import ascents_in_period, read_period
from .serializers import (
    AscentCompletionSerializer, AscentParticipantSerializer, AscentReportSerializer, AscentSerializer, ClimberMountainCountSerializer,
    ClimberSerializer, ClubSerializer, MountainCountSerializer, MountainSerializer,
    PeriodSerializer,
)


PERIOD_PARAMETERS = [
    OpenApiParameter(
        "date_from", OpenApiTypes.DATE, description="Начало периода включительно. Передавайте обе даты вместе.",
        examples=[OpenApiExample("Июль 2026", value="2026-07-01")],
    ),
    OpenApiParameter(
        "date_to", OpenApiTypes.DATE, description="Конец периода включительно (Europe/Moscow).",
        examples=[OpenApiExample("Июль 2026", value="2026-07-31")],
    ),
]


def delete_without_history_loss(instance):
    try:
        instance.delete()
    except ProtectedError:
        raise ValidationError("Запись используется в хронике восхождений и не может быть удалена.")


@extend_schema(tags=["Клубы"])
class ClubListCreateView(generics.ListCreateAPIView):
    queryset = Club.objects.all()
    serializer_class = ClubSerializer
    permission_classes = [IsAdminOrReadOnly]


@extend_schema(tags=["Клубы"])
class ClubDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Club.objects.all()
    serializer_class = ClubSerializer
    permission_classes = [IsAdminOrReadOnly]


@extend_schema(tags=["Альпинисты"])
@extend_schema_view(get=extend_schema(parameters=PERIOD_PARAMETERS))
class ClimberListCreateView(generics.ListCreateAPIView):
    serializer_class = ClimberSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        climbers = Climber.objects.select_related("club")
        period = read_period(self.request)
        if period:
            ascents = ascents_in_period(Ascent.objects.all(), period)
            climbers = climbers.filter(ascents__in=ascents).distinct()
        return climbers


@extend_schema(tags=["Альпинисты"])
class ClimberDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Climber.objects.select_related("club")
    serializer_class = ClimberSerializer
    permission_classes = [IsAdminOrReadOnly]

    def perform_destroy(self, instance):
        delete_without_history_loss(instance)


@extend_schema(tags=["Вершины"])
class MountainListCreateView(generics.ListCreateAPIView):
    queryset = Mountain.objects.all()
    serializer_class = MountainSerializer
    permission_classes = [IsAdminOrReadOnly]


@extend_schema(tags=["Вершины"])
class MountainDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Mountain.objects.all()
    serializer_class = MountainSerializer
    permission_classes = [IsAdminOrReadOnly]

    def perform_destroy(self, instance):
        delete_without_history_loss(instance)


@extend_schema(tags=["Восхождения"])
@extend_schema_view(get=extend_schema(parameters=PERIOD_PARAMETERS))
class AscentListCreateView(generics.ListCreateAPIView):
    serializer_class = AscentSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        ascents = Ascent.objects.select_related("mountain").prefetch_related(
            "participants__climber", "climbers__club",
        )
        period = read_period(self.request)
        if period:
            ascents = ascents_in_period(ascents, period)
        return ascents


@extend_schema(tags=["Восхождения"])
class AscentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Ascent.objects.select_related("mountain").prefetch_related(
        "participants__climber", "climbers__club",
    )
    serializer_class = AscentSerializer
    permission_classes = [IsAdminOrReadOnly]


class AscentCompletionView(APIView):
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(tags=["Восхождения"], summary="Атомарно сохранить итоги группы и каждого участника",
                   request=AscentCompletionSerializer, responses=AscentSerializer)
    @transaction.atomic
    def post(self, request, pk):
        ascent = get_object_or_404(Ascent.objects.select_for_update(), pk=pk)
        serializer = AscentCompletionSerializer(data=request.data, context={"ascent": ascent})
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        results = data.pop("participants")
        for field, value in data.items():
            setattr(ascent, field, value)
        ascent.save(update_fields=list(data))
        for row in results:
            values = dict(row)
            participant_id = values.pop("id")
            ascent.participants.filter(pk=participant_id).update(**values)
        return Response(AscentSerializer(ascent).data)


@extend_schema(tags=["Участники"])
@extend_schema_view(get=extend_schema(parameters=[OpenApiParameter(
    "ascent", OpenApiTypes.INT, description="ID восхождения для просмотра состава одной группы.",
)]))
class ParticipantListCreateView(generics.ListCreateAPIView):
    serializer_class = AscentParticipantSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        participants = AscentParticipant.objects.select_related("climber")
        ascent_id = self.request.query_params.get("ascent")
        if ascent_id is not None:
            if not ascent_id.isdecimal():
                raise ValidationError({"ascent": "Укажите целочисленный ID восхождения."})
            participants = participants.filter(ascent_id=ascent_id)
        return participants


@extend_schema(tags=["Участники"])
class ParticipantDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = AscentParticipant.objects.select_related("climber")
    serializer_class = AscentParticipantSerializer
    permission_classes = [IsAdminOrReadOnly]


@extend_schema(tags=["Статистика"], summary="Число разных альпинистов на каждой горе")
class MountainClimberCountView(generics.ListAPIView):
    """Количество разных альпинистов на каждой горе, включая нулевые значения."""
    serializer_class = MountainCountSerializer
    queryset = Mountain.objects.annotate(climbers_count=Count(
        "ascents__participants__climber", distinct=True,
        filter=Q(ascents__actual_start_at__isnull=False),
    )).order_by("name", "id")


@extend_schema(tags=["Статистика"], summary="Вершины без состоявшихся восхождений")
class MountainWithoutAscentsView(generics.ListAPIView):
    serializer_class = MountainSerializer
    queryset = Mountain.objects.exclude(ascents__actual_start_at__isnull=False)


@extend_schema(tags=["Статистика"], summary="Число восхождений каждого человека на каждую гору")
class ClimberMountainCountView(generics.ListAPIView):
    serializer_class = ClimberMountainCountSerializer
    queryset = (
        AscentParticipant.objects.filter(ascent__actual_start_at__isnull=False)
        .order_by()
        .values(
            "climber_id", climber_name=F("climber__full_name"),
            mountain_id=F("ascent__mountain_id"), mountain_name=F("ascent__mountain__name"),
        )
        .annotate(ascents_count=Count("ascent_id"))
        .order_by("climber_name", "climber_id", "mountain_name", "mountain_id")
    )


class AscentReportView(APIView):
    @extend_schema(
        tags=["Отчёт"], summary="Хронологический отчёт по вершинам за период",
        parameters=[PeriodSerializer], responses=AscentReportSerializer,
    )
    def get(self, request):
        period = read_period(request, required=True)
        ascents = ascents_in_period(Ascent.objects.all(), period).annotate(
            participants_count=Count("participants"),
        ).order_by("actual_start_at", "id")
        mountains = Mountain.objects.prefetch_related(
            Prefetch("ascents", queryset=ascents, to_attr="report_ascents"),
        )

        rows = []
        total_groups = 0
        total_participants = 0
        for mountain in mountains:
            groups = []
            for ascent in mountain.report_ascents:
                groups.append({
                    "id": ascent.id,
                    "route_description": ascent.route_description,
                    "planned_start_at": ascent.planned_start_at,
                    "planned_end_at": ascent.planned_end_at,
                    "actual_start_at": ascent.actual_start_at,
                    "actual_end_at": ascent.actual_end_at,
                    "group_success": ascent.group_success,
                    "group_notes": ascent.group_notes,
                    "participants_count": ascent.participants_count,
                })
                total_groups += 1
                total_participants += ascent.participants_count
            rows.append({"mountain": MountainSerializer(mountain).data, "groups": groups})

        return Response({
            **period,
            "mountains": rows,
            "total_groups": total_groups,
            # Один человек в двух группах учитывается дважды в сумме членов групп.
            "total_participants": total_participants,
            "unique_climbers": AscentParticipant.objects.filter(ascent__in=ascents).values(
                "climber_id",
            ).distinct().count(),
        })
