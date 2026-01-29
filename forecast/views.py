from django.forms.models import BaseModelForm
from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView
    )
from django.core.serializers.json import DjangoJSONEncoder
import json
from .models import Transactions, AccountProvider
from .forms import AccountProviderForm
import forecast.line_graph.main as line_graph
from bootstrap_datepicker_plus.widgets import DatePickerInput
from currency_symbols import CurrencySymbols
import datetime



class TransactionsListView(ListView):
    model = Transactions
    template_name = 'forecast/home.html' # <app>/<model>_<viewtype>.html
    # context_object_name = 'transactions'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_id_logged_in = self.request.user.id
        # This will fetch transactions with account provider data in a single query
        list_transactions = []
        list_accounts = []
        transactions = []
        currencySymbol = "GBP"
        dateRange= 365
        if user_id_logged_in != None:
            has_account_providers = AccountProvider.objects.filter(user=user_id_logged_in).exists()
            has_transactions = Transactions.objects.filter(user=user_id_logged_in).exists()
            if has_account_providers and has_transactions:
                dateRange = self.request.user.profile.date_range
                # balanceToday = float(balance)
                currencySymbol = CurrencySymbols.get_symbol(self.request.user.profile.currency)
                transactions = Transactions.objects.select_related('account_provider_from').filter(
                    user=user_id_logged_in).values(
                    # Transactions fields
                    'id',
                    'label',
                    'date_start',
                    'transaction',
                    'date_end',
                    'occurrence',
                    'account_provider_to',
                    # AccountProvider fields - use account_provider__ prefix
                    'account_provider_from__id',
                    'account_provider_from__name',
                    'account_provider_from__balance',

                    # any other AccountProvider fields you have
                )

                # transactions = Transactions.objects.filter(user=user_id_logged_in)
                list_transactions = list(transactions)
                account_providers = AccountProvider.objects.filter(user=user_id_logged_in)
                list_accounts = list(account_providers.values())


                listDates, account_name_and_balances = line_graph.main(list_transactions, list_accounts, dateRange)

                context.update({
                    'transactions': transactions,
                    'x_axis': listDates,
                    'plots': json.dumps(account_name_and_balances, cls=DjangoJSONEncoder),  # Convert to JSON
                    'currencySymbol': currencySymbol,
                    # 'test': 'test',
                    # 'test2': 'second test'
                })
        return context


class TransactionsDetailView(UserPassesTestMixin, DetailView):
    model = Transactions

    def test_func(self):
        transaction = self.get_object()
        if self.request.user == transaction.user:
            return True
        return False


class TransactionsCreateView(LoginRequiredMixin, CreateView):
    model = Transactions
    fields = ['label', 'date_start', 'transaction', 'date_end', 'occurrence', 'account_provider_from',
              'account_provider_to']
    success_url = '/' # Trying to redirect user to the home page after creating a transaction

    def get_form(self):
        form = super().get_form()
        form.fields['date_start'].widget = DatePickerInput()
        # form.fields['transaction'].format = ''
        form.fields['date_start'].disable = True  # Not working, can type currently.
        form.fields['date_start'].initial = datetime.date.today
        form.fields['date_end'].widget = DatePickerInput()
        form.fields['date_end'].required = False
        form.fields['date_end'].disable = True  # Not working can type currently.
        # form.fields['occurrence'].widget.attrs.update({"class": "form-control"})
        return form


    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class TransactionsUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Transactions
    # form_class = TransactionsUpdateForm
    fields = ['label', 'date_start', 'transaction', 'date_end', 'occurrence', 'account_provider_from',
              'account_provider_to']
    success_url = '/' # Trying to redirect user to the home page after creating a transaction
    def get_form(self):
        form = super().get_form()
        form.fields['date_start'].widget = DatePickerInput()
        form.fields['date_start'].disable = True  # Not working, can type currently.
        # form.fields['transaction'].widget.attrs = {'onclick': 'commas(self)'}
        form.fields['transaction'].widget.attrs = {'step': '0.01', 'value': 0}
        form.fields['date_end'].widget = DatePickerInput()
        form.fields['date_end'].required = False
        form.fields['date_end'].disable = True  # Not working can type currently.
        # form.fields['occurrence'].widget.attrs.update({"class": "form-control"})

        return form


    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
    
    def test_func(self):
        transaction = self.get_object()
        if self.request.user == transaction.user:
            return True
        return False

class TransactionsDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Transactions
    success_url = '/'

    def test_func(self):
        transaction = self.get_object()
        if self.request.user == transaction.user:
            return True
        return False

def about(request):
    return render(request, 'forecast/about.html', {'title': 'About'})




class PlotSettingsView(LoginRequiredMixin, ListView):
    model = AccountProvider
    template_name = 'forecast/plot_settings.html'
    context_object_name = 'account_providers'

    def get_queryset(self):
        return AccountProvider.objects.filter(user=self.request.user)

class AccountProviderCreateView(LoginRequiredMixin, CreateView):
    model = AccountProvider
    form_class = AccountProviderForm
    template_name = 'forecast/account_provider_form.html'
    success_url = reverse_lazy('plot-settings')

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Account provider added successfully!')
        return super().form_valid(form)

class AccountProviderUpdateView(LoginRequiredMixin, UpdateView):
    model = AccountProvider
    form_class = AccountProviderForm
    template_name = 'forecast/account_provider_form.html'
    success_url = reverse_lazy('plot-settings')

    def get_queryset(self):
        return AccountProvider.objects.filter(user=self.request.user)

class AccountProviderDeleteView(LoginRequiredMixin, DeleteView):
    model = AccountProvider
    success_url = reverse_lazy('plot-settings')
    template_name = 'forecast/account_provider_confirm_delete.html'

    def get_queryset(self):
        return AccountProvider.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Account provider deleted successfully!')
        return super().delete(request, *args, **kwargs)
