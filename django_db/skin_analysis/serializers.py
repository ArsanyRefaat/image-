from rest_framework import serializers
from .models import SkinAnalysis, Product, ProductRecommendation


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"


class ProductRecommendationSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = ProductRecommendation
        fields = ("product", "relevance_score", "reason")


class SkinAnalysisSerializer(serializers.ModelSerializer):
    recommendations = ProductRecommendationSerializer(many=True, read_only=True)
    detected_issues = serializers.ReadOnlyField()
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = SkinAnalysis
        fields = (
            "id", "user", "image", "created_at",
            "skin_type", "skin_type_confidence",
            "prob_dry", "prob_normal", "prob_oily",
            "has_acne", "has_dark_spots", "has_wrinkles", "has_redness", "has_large_pores",
            "score_acne", "score_dark_spots", "score_wrinkles", "score_redness", "score_large_pores",
            "detected_issues",
            "recommendations",
        )
        read_only_fields = ("id", "created_at", "detected_issues", "recommendations")


class SkinAnalysisCreateSerializer(serializers.ModelSerializer):
    """Used when saving a result from the FastAPI model inference."""

    class Meta:
        model = SkinAnalysis
        fields = (
            "image",
            "skin_type", "skin_type_confidence",
            "prob_dry", "prob_normal", "prob_oily",
            "has_acne", "has_dark_spots", "has_wrinkles", "has_redness", "has_large_pores",
            "score_acne", "score_dark_spots", "score_wrinkles", "score_redness", "score_large_pores",
        )
