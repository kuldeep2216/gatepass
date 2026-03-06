from rest_framework import serializers
from .models import GatePass, Approval, GateEvent

class GatePassSerializer(serializers.ModelSerializer):
    class Meta:
        model = GatePass
        fields = "__all__"

class ApprovalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Approval
        fields = "__all__"

class GateEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = GateEvent
        fields = "__all__"