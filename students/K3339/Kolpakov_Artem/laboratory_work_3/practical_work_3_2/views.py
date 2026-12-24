from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profession, Skill, SkillOfWarrior, Warrior
from .serializers import (
    ProfessionSerializer, SkillOfWarriorSerializer, SkillSerializer,
    WarriorDetailSerializer, WarriorProfessionSerializer, WarriorSerializer,
    WarriorSkillSerializer,
)


@extend_schema(tags=["Практика 3.2"])
class SkillAPIView(APIView):
    """Задание: просмотр и добавление скилов через APIView."""

    @extend_schema(responses=SkillSerializer(many=True))
    def get(self, request):
        skills = Skill.objects.order_by("id")
        return Response(SkillSerializer(skills, many=True).data)

    @extend_schema(request=SkillSerializer, responses={201: SkillSerializer})
    def post(self, request):
        serializer = SkillSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(tags=["Практика 3.2"])
class ProfessionListCreateView(generics.ListCreateAPIView):
    queryset = Profession.objects.order_by("id")
    serializer_class = ProfessionSerializer


@extend_schema(tags=["Практика 3.2"])
class WarriorListCreateView(generics.ListCreateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


@extend_schema(tags=["Практика 3.2"])
class WarriorProfessionListView(generics.ListAPIView):
    queryset = Warrior.objects.select_related("profession")
    serializer_class = WarriorProfessionSerializer


@extend_schema(tags=["Практика 3.2"])
class WarriorSkillListView(generics.ListAPIView):
    queryset = Warrior.objects.prefetch_related("warrior_skills__skill")
    serializer_class = WarriorSkillSerializer


@extend_schema(tags=["Практика 3.2"])
class WarriorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Warrior.objects.select_related("profession").prefetch_related("warrior_skills__skill")
    serializer_class = WarriorDetailSerializer


@extend_schema(tags=["Практика 3.2"])
class WarriorSkillCreateView(generics.ListCreateAPIView):
    queryset = SkillOfWarrior.objects.select_related("skill").order_by("id")
    serializer_class = SkillOfWarriorSerializer
