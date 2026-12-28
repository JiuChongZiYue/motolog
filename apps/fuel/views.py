from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from apps.garage.models import Motorcycle
from .models import FuelRecord
from .forms import FuelRecordForm
from apps.core.quotas import QUOTA_LIMITS, get_fuel_quota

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
    ).order_by('year', 'brand', 'model')

    motorcycle_quotas = [
        {
            'motorcycle': motorcycle,
            'quota': get_fuel_quota(motorcycle),
        }
        for motorcycle in motorcycles
    ]

    if request.method == 'POST':
        form = FuelRecordForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():
            fuel_record = form.save(commit=False)

            motorcycle = fuel_record.motorcycle

            quota = get_fuel_quota(motorcycle)

            if not quota['allowed']:
                return redirect(
                    'fuel:quota_confirmation',
                    pk=motorcycle.pk
                )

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
        {
            'form': form,
            'motorcycle_quotas': motorcycle_quotas,
        }
    )




@login_required
def quota_confirmation(request, pk):

    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    quota_limit = QUOTA_LIMITS['fuel_per_motorcycle']

    records = FuelRecord.objects.filter(
        motorcycle=motorcycle
    )

    record_count = records.count()

    # Check whether the user has already deleted a record.
    if record_count < quota_limit:
        messages.info(
            request,
            'You have available space for another fuel record.'
        )
        return redirect('fuel:add_fuel_record')

    oldest_record = records.order_by(
        'refueling_date',
        'id'
    ).first()

    if request.method == 'POST':

        oldest_record.delete()

        messages.success(
            request,
            'The oldest fuel record was deleted. You can now add a new record.'
        )

        return redirect('fuel:add_fuel_record')

    return render(request, 'fuel/quota_confirmation.html', {
        'motorcycle': motorcycle,
        'oldest_record': oldest_record,
        'quota_limit': quota_limit,
    })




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



