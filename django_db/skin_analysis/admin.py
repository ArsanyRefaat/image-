from django.contrib import admin
from .models import SkinAnalysis, Product, ProductRecommendation


class ProductRecommendationInline(admin.TabularInline):
    model = ProductRecommendation
    extra = 0
    readonly_fields = ("relevance_score",)


@admin.register(SkinAnalysis)
class SkinAnalysisAdmin(admin.ModelAdmin):
    list_display = (
        "id", "user", "skin_type", "skin_type_confidence",
        "has_acne", "has_dark_spots", "has_wrinkles",
        "has_redness", "has_large_pores", "created_at",
    )
    list_filter = ("skin_type", "has_acne", "has_dark_spots", "has_wrinkles", "has_redness", "has_large_pores")
    search_fields = ("user__username",)
    readonly_fields = ("created_at",)
    inlines = [ProductRecommendationInline]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "brand", "price", "suitable_for_dry", "suitable_for_normal", "suitable_for_oily")
    list_filter = (
        "suitable_for_dry", "suitable_for_normal", "suitable_for_oily",
        "targets_acne", "targets_dark_spots", "targets_wrinkles",
        "targets_redness", "targets_large_pores",
    )
    search_fields = ("name", "brand")


@admin.register(ProductRecommendation)
class ProductRecommendationAdmin(admin.ModelAdmin):
    list_display = ("analysis", "product", "relevance_score")
    list_filter = ("product__brand",)
