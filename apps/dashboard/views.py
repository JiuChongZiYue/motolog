from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from apps.garage import models
from apps.garage.models import Motorcycle
from apps.records.models import MaintenanceRecord
# from django.shortcuts import get_object_or_404
from django.db.models import Sum
from django.db.models.functions import ExtractYear


# Create your views here.

@login_required
def index(request):

    motorcycles = Motorcycle.objects.filter(
        owner=request.user
    )

    total_motorcycles_owned = motorcycles.count()

    total_odometer = Motorcycle.objects.filter(
        owner=request.user
    ).aggregate(
        total=Sum('current_odometer')
    )['total'] or 0




    # Calculate the total maintenance cost for all motorcycles owned by the user
    maintenance_records = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user
    )

    maintenance_summary = maintenance_records.aggregate(
        total_cost=Sum('cost')
    )

    total_maintenance_cost = maintenance_summary['total_cost'] or 0


    # Annotate each motorcycle with its total maintenance cost
    motorcycles = Motorcycle.objects.filter(
        owner=request.user
    ).annotate(
        each_maintenance_cost=Sum('maintenance_records__cost')
    )



    # yearly maintenance expense for all motorcycles owned by the user
    yearly_maintenance = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user
    ).annotate(
        year=ExtractYear('maintenance_date')
    ).values(
        'year'
    ).annotate(
        yearly_total=Sum('cost')
    ).order_by('year')

    # yearly maintenance expense for each motorcycle owned by the user

    yearly_maintenance_per_motorcycle = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user
    ).annotate(
        year=ExtractYear('maintenance_date')
    ).values(
        'motorcycle__id', 'motorcycle__year', 'motorcycle__brand', 'motorcycle__model', 'year'
    ).annotate(
        yearly_total=Sum('cost')
    ).order_by('motorcycle__id', 'year')


    expenses_by_motorcycle = {}

    for record in yearly_maintenance_per_motorcycle:

        motorcycle_id = record['motorcycle__id']

        if motorcycle_id not in expenses_by_motorcycle:
            expenses_by_motorcycle[motorcycle_id] = {
                'brand': record['motorcycle__brand'],
                'model': record['motorcycle__model'],
                'bike_year': record['motorcycle__year'],
                'yearly_expenses': []
            }

        expenses_by_motorcycle[motorcycle_id]['yearly_expenses'].append({
            'year': record['year'],
            'total': record['yearly_total']
        })

    

    # print (yearly_maintenance_per_motorcycle)

    # Money spent on maintenance for each motorcycle owned by the user
    motorcycle_expenses = Motorcycle.objects.filter(
        owner=request.user
    ).annotate(
        total_cost=Sum('maintenance_records__cost')
    )



    return render(request, 'dashboard/index.html', {
        'motorcycles': motorcycles, 
        'total_motorcycles_owned': total_motorcycles_owned,
        'total_odometer': total_odometer,
        'total_maintenance_cost': total_maintenance_cost,

        'yearly_maintenance': yearly_maintenance,
        'yearly_maintenance_per_motorcycle': yearly_maintenance_per_motorcycle,
        'expenses_by_motorcycle': expenses_by_motorcycle,
        'motorcycle_expenses': motorcycle_expenses
        })


@login_required
def graphs(request):
    # Chart data and graph page
    motorcycles = Motorcycle.objects.filter(
        owner=request.user
    )


    # yearly maintenance expense for all motorcycles owned by the user
    yearly_maintenance = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user
    ).annotate(
        year=ExtractYear('maintenance_date')
    ).values(
        'year'
    ).annotate(
        yearly_total=Sum('cost')
    ).order_by('year')


    # Money spent on maintenance for each motorcycle owned by the user
    motorcycle_expenses = Motorcycle.objects.filter(
        owner=request.user
    ).annotate(
        total_cost=Sum('maintenance_records__cost')
    )



    # Prepare yearly expenses for Chart.js
    yearly_chart_data = list(yearly_maintenance)

    # Prepare motorcycle expenses for Chart.js
    motorcycle_chart_data = []

    for motorcycle in motorcycle_expenses:
        brand_name = (
            motorcycle.custom_brand
            if motorcycle.brand == 'other'
            else motorcycle.get_brand_display()
        )

        motorcycle_chart_data.append({
            'label': f'{brand_name} {motorcycle.model} ({motorcycle.year})',
            'total': motorcycle.total_cost or 0,
        })




    return render(request, 'dashboard/graphs.html', {
        'yearly_chart_data': yearly_chart_data,
        'motorcycle_chart_data': motorcycle_chart_data,
    })
