from django.db import models
from django.contrib.auth.models import User


SKIN_TYPE_CHOICES = [
    ("dry", "Dry"),
    ("normal", "Normal"),
    ("oily", "Oily"),
]


class SkinAnalysis(models.Model):
    """Stores each skin image analysis result."""

    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="analyses"
    )
    image = models.ImageField(upload_to="analyses/%Y/%m/%d/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Skin type result
    skin_type = models.CharField(max_length=10, choices=SKIN_TYPE_CHOICES)
    skin_type_confidence = models.FloatField()

    # Per-type probabilities (0.0 – 1.0)
    prob_dry = models.FloatField(default=0.0)
    prob_normal = models.FloatField(default=0.0)
    prob_oily = models.FloatField(default=0.0)

    # Detected issues (True = detected above threshold)
    has_acne = models.BooleanField(default=False)
    has_dark_spots = models.BooleanField(default=False)
    has_wrinkles = models.BooleanField(default=False)
    has_redness = models.BooleanField(default=False)
    has_large_pores = models.BooleanField(default=False)

    # Issue confidence scores (0.0 – 1.0)
    score_acne = models.FloatField(default=0.0)
    score_dark_spots = models.FloatField(default=0.0)
    score_wrinkles = models.FloatField(default=0.0)
    score_redness = models.FloatField(default=0.0)
    score_large_pores = models.FloatField(default=0.0)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Skin Analysis"
        verbose_name_plural = "Skin Analyses"

    def __str__(self):
        owner = self.user.username if self.user else "anonymous"
        return f"{owner} — {self.skin_type} ({self.created_at:%Y-%m-%d %H:%M})"

    @property
    def detected_issues(self):
        issues = []
        if self.has_acne:
            issues.append("acne")
        if self.has_dark_spots:
            issues.append("dark_spots")
        if self.has_wrinkles:
            issues.append("wrinkles")
        if self.has_redness:
            issues.append("redness")
        if self.has_large_pores:
            issues.append("large_pores")
        return issues


class Product(models.Model):
    """Skincare products that can be recommended."""

    name = models.CharField(max_length=200)
    brand = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="products/", null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    # Which skin types this product is suitable for (stored as comma-separated values)
    suitable_for_dry = models.BooleanField(default=False)
    suitable_for_normal = models.BooleanField(default=False)
    suitable_for_oily = models.BooleanField(default=False)

    # Which skin issues this product targets
    targets_acne = models.BooleanField(default=False)
    targets_dark_spots = models.BooleanField(default=False)
    targets_wrinkles = models.BooleanField(default=False)
    targets_redness = models.BooleanField(default=False)
    targets_large_pores = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["brand", "name"]

    def __str__(self):
        return f"{self.brand} — {self.name}"


class ProductRecommendation(models.Model):
    """Links an analysis result to recommended products."""

    analysis = models.ForeignKey(
        SkinAnalysis, on_delete=models.CASCADE, related_name="recommendations"
    )
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="recommendations"
    )
    relevance_score = models.FloatField(default=0.0)
    reason = models.TextField(blank=True)

    class Meta:
        ordering = ["-relevance_score"]
        unique_together = ("analysis", "product")

    def __str__(self):
        return f"{self.product.name} → analysis #{self.analysis.id}"
