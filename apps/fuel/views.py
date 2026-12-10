from django.shortcuts import render, redirect, get_object_or_404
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

    if request.method == 'POST':
        form = FuelRecordForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():
            fuel_record = form.save(commit=False)

            motorcycle = fuel_record.motorcycle

            if fuel_record.odometer_reading > motorcycle.current_odometer:
                motorcycle.current_odometer = fuel_record.odometer_reading
                motorcycle.save(update_fields=['current_odometer'])

            fuel_record.save()

            messages.success(
                request,
                'Fuel record added successfully!'
            )

            return redirect('fuel:index')

    else:
        form = FuelRecordForm(user=request.user)

    return render(
        request,
        'fuel/add_fuel_record.html',
        {'form': form}
    )



@login_required
def edit_fuel_record(request, pk):

    fuel_record = get_object_or_404(
        FuelRecord,
        pk=pk,
        motorcycle__owner=request.user
    )

    if request.method == 'POST':
        form = FuelRecordForm(
            request.POST,
            instance=fuel_record,
            user=request.user
        )

        if form.is_valid():
            fuel_record = form.save(commit=False)

            motorcycle = fuel_record.motorcycle

            if fuel_record.odometer_reading > motorcycle.current_odometer:
                motorcycle.current_odometer = fuel_record.odometer_reading
                motorcycle.save(update_fields=['current_odometer'])

            fuel_record.save()

            messages.success(
                request,
                'Fuel record updated successfully!'
            )

            return redirect('fuel:index')

    else:
        form = FuelRecordForm(
            instance=fuel_record,
            user=request.user
        )

    return render(
        request,
        'fuel/edit_fuel_record.html',
        {'form': form, 'fuel_record': fuel_record}
    )


@login_required
def delete_fuel_record(request, pk):

    fuel_record = get_object_or_404(
        FuelRecord,
        pk=pk,
        motorcycle__owner=request.user
    )

    if request.method == 'POST':
        fuel_record.delete()

        messages.success(
            request,
            'Fuel record deleted successfully!'
        )

        return redirect('fuel:index')

    return render(
        request,
        'fuel/delete_fuel_record.html',
        {'fuel_record': fuel_record}
    )



