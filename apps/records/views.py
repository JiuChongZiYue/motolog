from django.shortcuts import redirect, render
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Motorcycle, MaintenanceRecord
from .forms import MaintenanceRecordForm

# Create your views here.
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

def view_all_records(request):

    records = MaintenanceRecord.objects.filter(motorcycle__owner=request.user)

    return render(request, 'records/view_all_records.html', {
        'records': records
    })


@login_required
def add_record(request, pk):

    # raise 404 not found error if the motorcycle does not exist or does not belong to the user
    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    if request.method == 'POST':
        form = MaintenanceRecordForm(request.POST)

        if form.is_valid():
            new_record = form.save(commit=False)
            new_record.motorcycle = motorcycle
            new_record.save()


            return redirect('records:view_records', pk=motorcycle.pk)
    
    else:
        form = MaintenanceRecordForm()
    return render(request, 'records/add_record.html', {'form': form})