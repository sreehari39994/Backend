from rest_framework import serializers
from .models import Candidate

class CandidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidate
        fields = ["id", "name", "party", "age", "description", "created_at"]
        read_only_fields = ["id", "created_at"]


class VoteCreateSerializer(serializers.Serializer):
    candidate_id = serializers.IntegerField()

class MyVoteStatusSerializer(serializers.Serializer):
    has_voted = serializers.BooleanField()
    candidate_id = serializers.IntegerField(required=False)
    candidate_name = serializers.CharField(required=False)
    candidate_party = serializers.CharField(required=False)

class DashboardStatsSerializer(serializers.Serializer):
    total_voters = serializers.IntegerField()
    total_candidates = serializers.IntegerField()
    total_votes = serializers.IntegerField()

class CandidateVoteCountSerializer(serializers.ModelSerializer):
    total_votes = serializers.IntegerField(read_only=True)

    class Meta:
        model = Candidate
        fields = [
            "id",
            "name",
            "party",
            "age",
            "description",
            "total_votes",
        ]