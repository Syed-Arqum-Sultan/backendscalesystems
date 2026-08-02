from django.db import models


class FeatureFlag(models.Model):
    key = models.CharField(max_length=64, unique=True)
    enabled = models.BooleanField(default=False)
    description = models.CharField(max_length=255, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "ops_feature_flag"

    def __str__(self):
        return self.key
