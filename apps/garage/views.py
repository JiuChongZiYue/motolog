from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Motorcycle
from .forms import MotorcycleForm, OdometerUpdateForm
from django.shortcuts import redirect
from django.shortcuts import get_object_or_404
from apps.core.quotas import get_motorcycle_quota
from django.contrib import messages


@login_required
def index(request):
    motorcycles = Motorcycle.objects.filter(
        owner=request.user
    )

    return render(
        request,
        'garage/index.html',
        {'motorcycles': motorcycles, 
         'user': request.user}
    )


@login_required
def add_motorcycle(request):
    quota = get_motorcycle_quota(request.user)

    if not quota['allowed']:
        messages.error(
            request,
            'You have reached the maximum of '
            f"{quota['limit']} motorcycles per account."
        )
        return redirect('garage:index')

    if request.method == 'POST':
        form = MotorcycleForm(request.POST, request.FILES)

        if form.is_valid():
            motorcycle = form.save(commit=False)
            motorcycle.owner = request.user
            motorcycle.save()

            messages.success(
                request,
                'Motorcycle added successfully!'
            )

            return redirect('garage:index')

    else:
        form = MotorcycleForm()

    return render(
        request,
        'garage/add_motorcycle.html',
        {
            'form': form,
            'quota': quota,
        }
    )


@login_required
def update_motorcycle(request, pk):

    # raise 404 not found error if the motorcycle does not exist or does not belong to the user
    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )
    old_image_name = motorcycle.image.name if motorcycle.image else None

    if request.method == 'POST':
        form = MotorcycleForm(request.POST, request.FILES, instance=motorcycle)
        if form.is_valid():
            updated_motorcycle = form.save()

            # delete the old image file from media/motorcycles/ folder if a new image is uploaded
            if old_image_name and old_image_name != updated_motorcycle.image.name:
                from django.core.files.storage import default_storage
                default_storage.delete(old_image_name)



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

        if motorcycle.image:
            # delete the image file from media/motorcycles/ folder
            motorcycle.image.delete(save=False)
        
        motorcycle.delete()
        return redirect('garage:index')

    
    return render(request, 'garage/delete_motorcycle.html', {'motorcycle': motorcycle})


@login_required
def motorcycle_detail(request, pk):
    motorcycle = get_object_or_404(
        Motorcycle,
        pk=pk,
        owner=request.user
    )

    if request.method == 'POST':
        form = OdometerUpdateForm(request.POST)
        

        if form.is_valid():
            new_reading = form.cleaned_data['current_odometer']
            # if new odometer reading is valid through the form validation: 
            # if the new reading is greater than the existing one
                
            # then updating the current odometer reading of the motorcycle 


            if new_reading > motorcycle.current_odometer:
                motorcycle.current_odometer = new_reading
                motorcycle.save()
                return redirect(
                    'garage:motorcycle_detail',
                    pk=pk
                )
            else:
                form.add_error(
                    'current_odometer',
                    'The new reading must be greater than the current reading.'
                )
    else:
        form = OdometerUpdateForm()

    return render(
        request,
        'garage/motorcycle_detail.html',
        {
            'motorcycle': motorcycle,
            'form': form
        }
    )