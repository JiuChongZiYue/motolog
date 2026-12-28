from django.shortcuts import redirect, render
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import MaintenanceRecord
from apps.garage.models import Motorcycle
from .forms import MaintenanceRecordForm
from django.db.models import Max, Prefetch
from django.contrib import messages
from apps.core.quotas import QUOTA_LIMITS

# Create your views here.
@login_required
def index(request):

    # Container for the most recent maintenance records for each motorcycle.
    recent_records = MaintenanceRecord.objects.order_by(
        '-maintenance_date',
        '-id'
    )[:3]

    motorcycles = Motorcycle.objects.filter(
        owner=request.user
    ).prefetch_related(
        Prefetch(
            'maintenance_records',
            queryset=recent_records,
            to_attr='recent_records'
        )
    )

    return render(request, 'records/index.html', {
        'motorcycles': motorcycles
    })

@login_required
def view_records(request, pk):

    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    records = MaintenanceRecord.objects.filter(motorcycle=motorcycle)

    return render(request, 'records/view_records.html', {
        'motorcycle': motorcycle,
        'records': records
    })


@login_required
def view_all_records(request):
    records = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user
    ).order_by('-maintenance_date', '-id')

    return render(request, 'records/view_all_records.html', {
        'records': records
    })


@login_required
def add_record(request, pk):
    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    quota_limit = QUOTA_LIMITS['maintenance_per_motorcycle']

    record_count = MaintenanceRecord.objects.filter(
        motorcycle=motorcycle
    ).count()

    if record_count >= quota_limit:
        return redirect(
            'records:quota_confirmation',
            pk=motorcycle.pk
        )

    highest_record_odometer = motorcycle.maintenance_records.aggregate(
        Max('odometer_reading')
    )['odometer_reading__max']

    if request.method == 'POST':
        form = MaintenanceRecordForm(request.POST)

        if form.is_valid():
            new_odometer = form.cleaned_data['odometer_reading']
            current_odometer = motorcycle.current_odometer

            # Check whether the new reading is older than either reference.
            lower_than_current = new_odometer < current_odometer
            lower_than_highest_record = (
                highest_record_odometer is not None
                and new_odometer < highest_record_odometer
            )

            confirmation_required = (
                lower_than_current or lower_than_highest_record
            )

            confirmed = request.POST.get('confirm_older_reading') == 'yes'

            if confirmation_required and not confirmed:
                return render(request, 'records/add_record.html', {
                    'form': form,
                    'motorcycle': motorcycle,
                    'show_odometer_warning': True,
                    'highest_record_odometer': highest_record_odometer,
                })

            # Save the maintenance record.
            new_record = form.save(commit=False)
            new_record.motorcycle = motorcycle
            new_record.save()

            # Only increase the motorcycle's odometer. Never decrease it.
            if new_odometer > current_odometer:
                motorcycle.current_odometer = new_odometer
                motorcycle.save(update_fields=['current_odometer'])

            return redirect('records:view_records', pk=motorcycle.pk)

    else:
        form = MaintenanceRecordForm()

    return render(request, 'records/add_record.html', {
        'form': form,
        'motorcycle': motorcycle,
        'highest_record_odometer': highest_record_odometer,
    })


@login_required
def update_record(request, pk):

    record = get_object_or_404(
        MaintenanceRecord,
        pk=pk,
        motorcycle__owner=request.user
    )

    motorcycle = record.motorcycle

    if request.method == 'POST':
        form = MaintenanceRecordForm(
            request.POST,
            instance=record
        )

        if form.is_valid():
            form.save()
            return redirect(
                'records:view_records',
                pk=motorcycle.pk
            )

    else:
        form = MaintenanceRecordForm(instance=record)

    return render(
        request,
        'records/update_record.html',
        {
            'form': form,
            'record': record,
            'motorcycle': motorcycle,
        }
    )


@login_required
def delete_record(request, pk):

    record = get_object_or_404(
        MaintenanceRecord,
        pk=pk,
        motorcycle__owner=request.user
    )

    if request.method == 'POST':
        motorcycle_pk = record.motorcycle.pk
        record.delete()
        return redirect('records:view_records', pk=motorcycle_pk)

    return render(request, 'records/delete_record.html', {'record': record})




@login_required
def quota_confirmation(request, pk):
    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    quota_limit = QUOTA_LIMITS['maintenance_per_motorcycle']

    records = MaintenanceRecord.objects.filter(
        motorcycle=motorcycle
    )

    record_count = records.count()

    # The user may have deleted a record already.
    if record_count < quota_limit:
        messages.info(
            request,
            'You have available space for another maintenance record.'
        )
        return redirect('records:add_record', pk=motorcycle.pk)

    oldest_record = records.order_by(
        'maintenance_date',
        'id'
    ).first()

    if request.method == 'POST':
        oldest_record.delete()

        messages.success(
            request,
            'The oldest maintenance record was deleted. You can now add a new record.'
        )

        return redirect('records:add_record', pk=motorcycle.pk)

    return render(request, 'records/quota_confirmation.html', {
        'motorcycle': motorcycle,
        'oldest_record': oldest_record,
        'quota_limit': quota_limit,
    })