from django.db import models
from django.contrib.auth.models import User
from PIL import Image
from django.utils.translation import gettext_lazy as _


# TODO: I want to be able to link two user accounts together so they can view and edit each others transactions.
#   I think that I would do this by adding a field to the profile class called id_joint_user_account.
#   Then the forecast view would filter the transactions by the user id of the person logged in and the id of the joint user.

class Profile(models.Model):
    # TODO: Move the following fields to a model called PlotSettings, possibly in the forecast/models.py file.
    class Currency(models.TextChoices):
        GBP = "GBP", _("GBP")
        USD = "USD", _("USD")
        EUR = "EUR", _("EUR")

    date_range = models.IntegerField(default=365)
    currency = models.CharField(
        max_length=10,
        choices=Currency.choices,
        default=Currency.GBP,
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(default='default.jpg', upload_to='profile_pics')

    def __str__(self):
        return f'{self.user.username} Profile'
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        img = Image.open(self.image.path)
        if img.height != img.width:  # TODO: Sort out the images so not squished
            left = 0
            top = 0
            right = 0
            bottom = 0
            difference = img.height - img.width
            if difference > 0:
                top = difference / 2
                bottom = difference / 2
            else:
                left = difference / 2
                right = difference / 2
            print(str(difference))
            img = img.crop((left,top,right,bottom))
        if img.height > 300 or img.width > 300:
            output_size = (300, 300)
            img.thumbnail(output_size)
            img = img.rotate(90)
            img.save(self.image.path)
            
