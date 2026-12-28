from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Prefetch

from .forms import ModificationForm
from .models import Modification
from apps.garage.models import Motorcycle
from apps.core.quotas import QUOTA_LIMITS, get_modification_quota


@login_required
def index(request):
    motorcycles = Motorcycle.objects.filter(
        owner=request.user
    ).prefetch_related(
        Prefetch(
            'modifications',
            queryset=Modification.objects.filter(
                owner=request.user
            ).order_by(
                '-modification_date', '-id'
            )[:5],
            to_attr='latest_modifications'
        )
    )

    return render(request, 'modifications/index.html', {
        'motorcycles': motorcycles,
    })


@login_required
def modification_list(request, pk):

    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    modifications = motorcycle.modifications.filter(
        owner=request.user
    ).order_by(
        '-modification_date', '-id'
    )

    return render(request, 'modifications/modification_list.html', {
        'motorcycle': motorcycle,
        'modifications': modifications,
    })


@login_required
def all_modifications(request):
    modifications = Modification.objects.filter(
        owner=request.user
    ).select_related(
        'motorcycle'
    ).order_by(
        '-modification_date', '-id'
    )

    return render(request, 'modifications/all_modifications.html', {
        'modifications': modifications,
    })


@login_required
def add_modification(request, pk):
    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user,
    )
    quota = get_modification_quota(motorcycle)

    if request.method == 'POST':
        form = ModificationForm(request.POST, user=request.user)
        form.fields.pop('motorcycle')

        if form.is_valid():
            modification = form.save(commit=False)
            modification.owner = request.user
            modification.motorcycle = motorcycle

            quota = get_modification_quota(motorcycle)

            if not quota['allowed']:
                return redirect(
                    'modifications:quota_confirmation',
                    pk=motorcycle.pk
                )

            modification.save()

            messages.success(request, 'Modification added successfully!')
            return redirect('modifications:index')
    else:
        form = ModificationForm(user=request.user)
        form.fields.pop('motorcycle')

    return render(request, 'modifications/add_modification.html', {
        'form': form,
        'motorcycle': motorcycle,
        'quota': quota,
    })






@login_required
def quota_confirmation(request, pk):

    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    quota_limit = QUOTA_LIMITS['modifications_per_motorcycle']

    records = Modification.objects.filter(
        motorcycle=motorcycle,
        owner=request.user
    )

    record_count = records.count()

    # Check whether the user has already deleted a modification.
    if record_count < quota_limit:
        messages.info(
            request,
            'You have available space for another modification.'
        )
        return redirect('modifications:add_modification', pk=motorcycle.pk)

    oldest_record = records.order_by(
        'modification_date',
        'id'
    ).first()

    if request.method == 'POST':

        oldest_record.delete()

        messages.success(
            request,
            'The oldest modification was deleted. You can now add a new modification.'
        )

        return redirect('modifications:add_modification', pk=motorcycle.pk)

    return render(request, 'modifications/quota_confirmation.html', {
        'motorcycle': motorcycle,
        'oldest_record': oldest_record,
        'quota_limit': quota_limit,
    })





@login_required
def edit_modification(request, pk):
    modification = get_object_or_404(
        Modification,
        pk=pk,
        owner=request.user,
    )

    if request.method == 'POST':
        form = ModificationForm(
            request.POST,
            instance=modification,
            user=request.user,
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Modification updated successfully!')
            return redirect('modifications:index')
    else:
        form = ModificationForm(instance=modification, user=request.user)

    return render(request, 'modifications/edit_modification.html', {
        'form': form,
        'modification': modification,
    })


@login_required
def delete_modification(request, pk):
    modification = get_object_or_404(
        Modification,
        pk=pk,
        owner=request.user,
    )

    if request.method == 'POST':
        modification.delete()
        messages.success(request, 'Modification deleted successfully!')
        return redirect('modifications:index')

    return render(request, 'modifications/delete_modification.html', {
        'modification': modification,
    })
