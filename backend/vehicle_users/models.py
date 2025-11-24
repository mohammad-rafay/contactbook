from django.db import models
from django.core.validators import RegexValidator, MinLengthValidator


# Create your models here.
class Vehicle_User(models.Model):
    name=models.CharField(max_length=255, null=False)
    email=models.EmailField(max_length=100, null=False, unique=True)
    mobile_number=models.CharField(
        max_length=20,
        null=False,
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{7,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ]
    )
    vehicle_number=models.CharField(max_length=15, unique=True, validators=[MinLengthValidator(4)])
    created_at=models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

    def clean(self):
        self.name = self.name.title()
        self.email = self.email.lower()
        self.vehicle_number = self.vehicle_number.replace('-', '').replace(' ', '')
        super().clean()
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Vehicle User'
        verbose_name_plural = 'Vehicle User'
        db_table = 'vehicle_user'
        indexes=[ 
            models.Index(fields=['email']),
            models.Index(fields=['mobile_number']),
            models.Index(fields=['vehicle_number']),
            models.Index(fields=['name'])
        ]
        
