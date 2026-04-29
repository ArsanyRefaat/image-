from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from .models import SkinAnalysis, Product, ProductRecommendation
from .serializers import (
    SkinAnalysisSerializer,
    SkinAnalysisCreateSerializer,
    ProductSerializer,
)


class SkinAnalysisListCreateView(generics.ListCreateAPIView):
    """GET  /api/analyses/  — current user's history
       POST /api/analyses/  — save a new analysis (multipart with image)"""

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return SkinAnalysisCreateSerializer
        return SkinAnalysisSerializer

    def get_queryset(self):
        return (
            SkinAnalysis.objects
            .filter(user=self.request.user)
            .select_related("user")
            .prefetch_related("recommendations__product")
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        analysis = serializer.save(user=self.request.user)
        self._auto_recommend(analysis)

    def _auto_recommend(self, analysis: SkinAnalysis):
        skin_type_field = f"suitable_for_{analysis.skin_type}"
        qs = Product.objects.filter(**{skin_type_field: True})

        issue_fields = {
            "has_acne": "targets_acne",
            "has_dark_spots": "targets_dark_spots",
            "has_wrinkles": "targets_wrinkles",
            "has_redness": "targets_redness",
            "has_large_pores": "targets_large_pores",
        }

        recommendations = []
        for product in qs:
            score = 0.5
            for issue_flag, product_flag in issue_fields.items():
                if getattr(analysis, issue_flag) and getattr(product, product_flag):
                    score += 0.1
            recommendations.append(
                ProductRecommendation(analysis=analysis, product=product, relevance_score=round(score, 2))
            )

        ProductRecommendation.objects.bulk_create(recommendations, ignore_conflicts=True)


class SkinAnalysisDetailView(generics.RetrieveDestroyAPIView):
    """GET/DELETE /api/analyses/<id>/  — owner only"""

    permission_classes = [IsAuthenticated]
    serializer_class = SkinAnalysisSerializer

    def get_queryset(self):
        return SkinAnalysis.objects.filter(user=self.request.user).prefetch_related("recommendations__product")


class ProductListView(generics.ListCreateAPIView):
    permission_classes = [AllowAny]
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [AllowAny]
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class AnalysisHistoryView(APIView):
    """GET /api/history/ — alias for the list view (authenticated)"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        analyses = (
            SkinAnalysis.objects
            .filter(user=request.user)
            .order_by("-created_at")
        )
        serializer = SkinAnalysisSerializer(analyses, many=True, context={"request": request})
        return Response(serializer.data)
