from django.db import models

class UserImage(models.Model):
    user_id = models.CharField(max_length=100)
    name = models.CharField(max_length=255)
    image_data = models.BinaryField()
    content_type = models.CharField(max_length=50, default='image/jpeg')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_images'
