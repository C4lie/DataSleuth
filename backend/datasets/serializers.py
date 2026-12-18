from rest_framework import serializers
from engine.cleaner import OPERATIONS


class OperationSerializer(serializers.Serializer):
    operation = serializers.ChoiceField(choices=OPERATIONS)
    column = serializers.CharField(
        allow_null=True,
        required=False,
        default=None,
        trim_whitespace=False,
        max_length=65536,
    )
    parameters = serializers.JSONField(required=False, default=dict)
    source_version = serializers.UUIDField()
    preview_token = serializers.CharField(required=False, max_length=10000)
    confirmed = serializers.BooleanField(required=False, default=False)

    def validate(self, attrs):
        unknown = set(self.initial_data) - set(self.fields)
        if unknown:
            raise serializers.ValidationError("Unexpected request fields.")
        if not isinstance(attrs["parameters"], dict):
            raise serializers.ValidationError("Parameters must be an object.")
        # DRF BooleanField accepts strings; confirmation must be the literal JSON boolean.
        if "confirmed" in self.initial_data and not isinstance(
            self.initial_data["confirmed"], bool
        ):
            raise serializers.ValidationError("Confirmation must be a JSON boolean.")
        return attrs
