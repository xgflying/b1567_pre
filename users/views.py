from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm, UserUpdateForm, ProfileUpdateForm
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from forecast.models import AccountProvider


class CustomLoginView(LoginView):
    template_name = 'users/login.html'

    def get_success_url(self):
        # Check if user has any account providers
        if not AccountProvider.objects.filter(user=self.request.user).exists():
            return reverse_lazy('plot-settings')
        return reverse_lazy('home')  # or whatever your default home URL is


class CustomLoginView(LoginView):
    template_name = 'users/login.html'

    def get_success_url(self):
        # Check if user has any account providers
        if not AccountProvider.objects.filter(user=self.request.user).exists():
            return reverse_lazy('plot-settings')
        return reverse_lazy('forecast-home')  # or whatever your default home URL is


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Your account {username} has been created! You are now able to log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request,'users/register.html', {'form': form})


@login_required
def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST,
                                   request.FILES,
                                   instance=request.user.profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, f'Your account has been updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }

    return render(request, 'users/profile.html', context)
