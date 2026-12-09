from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from apps.garage.models import Motorcycle
from .models import FuelRecord
from .forms import FuelRecordForm

# Create your views here.
@login_required
def index(request):
    fuel_records = FuelRecord.objects.filter(
        motorcycle__owner=request.user
    ).order_by('-refueling_date', '-id')

    return render(request, 'fuel/index.html', {
        'fuel_records': fuel_records
    })


@login_required
def add_fuel_record(request):

    motorcycles = Motorcycle.objects.filter(
        owner=request.user
    )

    if request.method == 'POST':
        form = FuelRecordForm(request.POST, user=request.user)

        if form.is_valid():
            fuel_record = form.save(commit=False)

            motorcycle = fuel_record.motorcycle

            # Update motorcycle odometer if the new reading is greater
            if fuel_record.odometer_reading > motorcycle.current_odometer:
                motorcycle.current_odometer = fuel_record.odometer_reading
                motorcycle.save(update_fields=['current_odometer'])

            fuel_record.save()

            messages.success(request, 'Fuel record added successfully!')
            return redirect('fuel:index')

    else:
        form = FuelRecordForm(user=request.user)

    return render(request, 'fuel/add_fuel_record.html', {
        'form': form,
        'motorcycles': motorcycles,
    })