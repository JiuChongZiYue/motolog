from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Motorcycle
from .forms import MotorcycleForm
from django.shortcuts import redirect
from django.shortcuts import get_object_or_404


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


@login_required
def update_motorcycle(request, pk):

    # raise 404 not found error if the motorcycle does not exist or does not belong to the user
    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    if request.method == 'POST':
        form = MotorcycleForm(request.POST, request.FILES, instance=motorcycle)
        if form.is_valid():
            form.save()
            return redirect('garage:index')
    else:
        form = MotorcycleForm(instance=motorcycle)
    return render(request, 'garage/update_motorcycle.html', {'form': form})


@login_required
def delete_motorcycle(request, pk):
    # raise 404 not found error if the motorcycle does not exist or does not belong to the user
    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    if request.method == 'POST':
        motorcycle.delete()
        return redirect('garage:index')

    
    return render(request, 'garage/delete_motorcycle.html', {'motorcycle': motorcycle})


