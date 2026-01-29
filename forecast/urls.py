from django.urls import path
from .views import (
    TransactionsListView,
    TransactionsDetailView,
    TransactionsCreateView,
    TransactionsUpdateView,
    TransactionsDeleteView,
    PlotSettingsView,
    AccountProviderCreateView,
    AccountProviderUpdateView,
    AccountProviderDeleteView,
)
from . import views

urlpatterns = [
    # path('', views.home, name ='forecast-home'),
    path('', TransactionsListView.as_view(), name ='forecast-home'),
    path('transactions/<int:pk>/', TransactionsDetailView.as_view(), name ='transactions-detail'),
    path('transactions/new/', TransactionsCreateView.as_view(), name ='transactions-create'),
    path('transactions/<int:pk>/update/', TransactionsUpdateView.as_view(), name ='transactions-update'),
    path('transactions/<int:pk>/delete/', TransactionsDeleteView.as_view(), name ='transactions-delete'),
    path('about/', views.about, name ='forecast-about'),
    path('settings/', PlotSettingsView.as_view(), name='plot-settings'),
    path('account-provider/new/', AccountProviderCreateView.as_view(), name='account-provider-create'),
    path('account-provider/<int:pk>/update/', AccountProviderUpdateView.as_view(), name='account-provider-update'),
    path('account-provider/<int:pk>/delete/', AccountProviderDeleteView.as_view(), name='account-provider-delete'),

]

