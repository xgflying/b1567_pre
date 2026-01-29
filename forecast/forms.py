from django import forms
from .models import AccountProvider, Transactions

class AccountProviderForm(forms.ModelForm):
    class Meta:
        model = AccountProvider
        fields = ['name', 'balance']