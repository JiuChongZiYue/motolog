from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages


from .forms import ActivityForm
from apps.activities.models import Activity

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