from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Motorcycle
from .forms import MotorcycleForm
from django.shortcuts import redirect


@login_required
def index(request):
    motorcycles = Motorcycle.objects.filter(
        owner=request.user
    )

    return render(
        request,
        'garage/index.html',
        {'motorcycles': motorcycles}
    )


@login_required
def add_motorcycle(request):
    if request.method == 'POST':
        form = MotorcycleForm(request.POST, request.FILES)
        if form.is_valid():
            motorcycle = form.save(commit=False)
            motorcycle.owner = request.user
            motorcycle.save()
            return redirect('garage:index')
    else:
        form = MotorcycleForm()
    return render(request, 'garage/add_motorcycle.html', {'form': form})