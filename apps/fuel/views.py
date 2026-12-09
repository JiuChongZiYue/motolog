from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.shortcuts import get_object_or_404

# Create your views here.
@login_required
def index(request):

    
    return render(
        request,
        'fuel/index.html',
    )