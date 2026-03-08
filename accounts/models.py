from django.db import models


class Face_Encode(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    face_encoding = models.JSONField()
    image = models.ImageField(upload_to="kyc_faces/", null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
            return self.name
    

class Face_Verification(models.Model):
    total_kyc_in_database = models.IntegerField(default=0)
    successful_kyc = models.IntegerField(default=0)
    failed_kycs = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return "Face Verification Stats"
