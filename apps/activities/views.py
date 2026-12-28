from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages


from .forms import ActivityForm
from apps.activities.models import Activity
from apps.core.quotas import QUOTA_LIMITS



@login_required
def index(request):

    user_activities = Activity.objects.filter(
        owner=request.user
    ).order_by('-date', '-id')

    return render(
        request,
        'activities/index.html',
        {
            'activities': user_activities,
        }
    )


@login_required
def add_activity(request):

    if request.method == 'POST':
        form = ActivityForm(request.POST, user=request.user)

        if form.is_valid():
            activity = form.save(commit=False)
            activity.owner = request.user

            quota_limit = QUOTA_LIMITS['activities_per_user']

            activity_count = Activity.objects.filter(
                owner=request.user
            ).count()

            if activity_count >= quota_limit:
                return redirect('activities:quota_confirmation')

            activity.save()

            messages.success(request, 'Activity added successfully!')
            return redirect('activities:index')

    else:
        form = ActivityForm(user=request.user)

    return render(
        request,
        'activities/add_activity.html',
        {'form': form}
    )


@login_required
def quota_confirmation(request):

    quota_limit = QUOTA_LIMITS['activities_per_user']

    records = Activity.objects.filter(
        owner=request.user
    )

    activity_count = records.count()

    # Check whether the user has already deleted an activity.
    if activity_count < quota_limit:
        messages.info(
            request,
            'You have available space for another activity.'
        )
        return redirect('activities:add_activity')

    oldest_record = records.order_by(
        'date',
        'id'
    ).first()

    if request.method == 'POST':

        oldest_record.delete()

        messages.success(
            request,
            'The oldest activity was deleted. You can now add a new activity.'
        )

        return redirect('activities:add_activity')

    return render(request, 'activities/quota_confirmation.html', {
        'oldest_record': oldest_record,
        'quota_limit': quota_limit,
    })


@login_required
def edit_activity(request, pk):

    activity = get_object_or_404(
        Activity,
        pk=pk,
        owner=request.user
    )

    if request.method == 'POST':
        form = ActivityForm(
            request.POST,
            instance=activity,
            user=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(request, 'Activity updated successfully!')
            return redirect('activities:index')

    else:
        form = ActivityForm(
            instance=activity,
            user=request.user
        )

    return render(
        request,
        'activities/edit_activity.html',
        {
            'form': form,
            'activity': activity,
        }
    )


@login_required
def delete_activity(request, pk):

    activity = get_object_or_404(
        Activity,
        pk=pk,
        owner=request.user
    )

    if request.method == 'POST':
        activity.delete()

        messages.success(request, 'Activity deleted successfully!')
        return redirect('activities:index')

    return render(
        request,
        'activities/delete_activity.html',
        {
            'activity': activity,
        }
    )