from django.shortcuts import render
from rest_framework.permissions import AllowAny
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Client, Project
from .serializers import (
    ClientSerializer, ClientDetailSerializer,
    ProjectSerializer, ProjectCreateSerializer
)

# List all clients or create a new one
class ClientListCreateView(generics.ListCreateAPIView):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


# Retrieve, update, delete client
class ClientRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Client.objects.all()
    serializer_class = ClientDetailSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return ClientSerializer
        return ClientDetailSerializer


# Create project for a specific client
from django.contrib.auth.models import User

class ProjectCreateView(generics.CreateAPIView):
    serializer_class = ProjectCreateSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        client_id = self.kwargs.get('client_id')
        client = get_object_or_404(Client, id=client_id)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        project = Project.objects.create(
            project_name=serializer.validated_data['project_name'],
            client=client,
            created_by=request.user
        )
        project.users.set(serializer.validated_data['users'])
        return Response(ProjectSerializer(project).data, status=status.HTTP_201_CREATED)


# List all projects assigned to logged-in user
class UserProjectsListView(generics.ListAPIView):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Project.objects.filter(users=self.request.user)
