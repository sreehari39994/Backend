from rest_framework.decorators import api_view, permission_classes
from django.contrib.auth.models import User
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema
from django.db.models import Count
from .models import Candidate, Vote
from .serializers import CandidateSerializer, CandidateVoteCountSerializer, DashboardStatsSerializer, MyVoteStatusSerializer, VoteCreateSerializer


@extend_schema(responses=CandidateSerializer(many=True))
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def candidate_list(request):
    qs = Candidate.objects.order_by("-created_at")
    serializer = CandidateSerializer(qs, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

@extend_schema(responses={200: None})
@api_view(["DELETE"])
@permission_classes([IsAuthenticated, IsAdminUser]) 
def candidate_delete(request, candidate_id):
    candidate = Candidate.objects.filter(id=candidate_id).first()
    if not candidate:
        return Response({"error": "Candidate not found"}, status=status.HTTP_404_NOT_FOUND)

    candidate.delete()
    return Response({"message": "Candidate deleted successfully"}, status=status.HTTP_200_OK)


@extend_schema(request=CandidateSerializer, responses={201: CandidateSerializer})
@api_view(["POST"])
@permission_classes([IsAuthenticated, IsAdminUser])  
def candidate_create(request):
    serializer = CandidateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    candidate = serializer.save()
    return Response(CandidateSerializer(candidate).data, status=status.HTTP_201_CREATED)



@extend_schema(request=VoteCreateSerializer, responses={201: None})
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def vote_create(request):
    serializer = VoteCreateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    candidate_id = serializer.validated_data["candidate_id"]
    candidate = Candidate.objects.filter(id=candidate_id).first()
    if not candidate:
        return Response({"error": "Candidate not found"}, status=status.HTTP_404_NOT_FOUND)

    
    if Vote.objects.filter(user=request.user).exists():
        return Response({"error": "You already voted"}, status=status.HTTP_400_BAD_REQUEST)

    Vote.objects.create(user=request.user, candidate=candidate)

    return Response({"message": f"Vote submitted for {candidate.name}"}, status=status.HTTP_201_CREATED)

@extend_schema(responses=MyVoteStatusSerializer)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_vote_status(request):
    vote = Vote.objects.select_related("candidate").filter(user=request.user).first()

    if not vote:
        return Response({"has_voted": False}, status=status.HTTP_200_OK)

    return Response({
        "has_voted": True,
        "candidate_id": vote.candidate.id,
        "candidate_name": vote.candidate.name,
        "candidate_party": vote.candidate.party,
    }, status=status.HTTP_200_OK)


@extend_schema(responses=DashboardStatsSerializer)
@api_view(["GET"])
@permission_classes([IsAuthenticated, IsAdminUser])
def dashboard_stats(request):
    data = {
        "total_voters": User.objects.count(),
        "total_candidates": Candidate.objects.count(),
        "total_votes": Vote.objects.count(),
        "remaining_voters": max(0, User.objects.count() - Vote.objects.count())
    }   
    return Response(data, status=status.HTTP_200_OK)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def candidate_vote_counts(request):

    candidates = (
        Candidate.objects
        .annotate(total_votes=Count("votes"))
        .order_by("-total_votes")
    )

    serializer = CandidateVoteCountSerializer(candidates, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)