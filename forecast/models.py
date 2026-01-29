from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError



class AccountProvider(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    balance = models.DecimalField(max_digits=19, decimal_places=2)
    datetime_last_modified = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name}"

    class Meta:
        unique_together = ['user', 'name']  # Prevent duplicate account providers per user

def validate_different_providers(value):
    # For field-level validation, we can't access the instance directly
    # We'll move this validation to the model's clean method instead
    return value



class Transactions(models.Model):
    class Occurrence(models.TextChoices):
        MONTHLY = "Monthly", _("Monthly")
        YEARLY = "Yearly", _("Yearly")
        WEEKLY = "Weekly", _("Weekly")
        ONCE = "Once", _("Once")

    occurrence = models.CharField(
        max_length=10,
        choices=Occurrence.choices,
        default=Occurrence.MONTHLY,
    )
    
    label = models.CharField(max_length=50)
    date_start = models.DateField()
    transaction = models.DecimalField(max_digits=19, decimal_places=2)
    date_end = models.DateField(null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    datetime_last_modified = models.DateTimeField(auto_now=True)
    account_provider_from = models.ForeignKey(
        AccountProvider,
        on_delete=models.CASCADE,
        related_name='transactions_from'
    )

    # New field for account_provider_to
    account_provider_to = models.ForeignKey(
        'AccountProvider',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='transactions_to',
    )

    def clean(self):
        super().clean()
        # Handle the validation here where we have access to both fields
        if self.account_provider_to and self.account_provider_from:
            if self.account_provider_to == self.account_provider_from:
                raise ValidationError({
                    'account_provider_to': 'Account provider "to" cannot be the same as account provider "from"'
                })

        if self.date_end and self.date_start and self.date_end < self.date_start:
            raise ValidationError({
                'date_end': 'End date must be after start date'
            })

    # TODO: run python manage.py makemigrations and python manage.py migrate to create the foreign key relationship
    #   Find the integer id of the account provider and enter it when prompted.


    def __str__(self):
        return self.label


