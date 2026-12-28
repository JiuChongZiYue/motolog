from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from apps.garage.models import Motorcycle
from apps.records.models import MaintenanceRecord
from apps.fuel.models import FuelRecord
from apps.activities.models import Activity
from apps.modifications.models import Modification

from django.db.models import (
    DecimalField,
    ExpressionWrapper,
    F,
    Sum,
    Value,
)

from django.db.models.functions import Coalesce
from django.db.models.functions import ExtractYear

from datetime import date, timedelta
from decimal import Decimal

from django.db.models.functions import TruncMonth, TruncYear
from django.utils import timezone


# Create your views here.

def maintenance_total_cost_expression(prefix=''):
    return ExpressionWrapper(
        Coalesce(
            F(f'{prefix}parts_cost'),
            Value(Decimal('0.00')),
        )
        + Coalesce(
            F(f'{prefix}labor_cost'),
            Value(Decimal('0.00')),
        ),
        output_field=DecimalField(max_digits=18, decimal_places=2),
    )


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
        total_cost=Sum(maintenance_total_cost_expression())
    )
    total_maintenance_cost = maintenance_summary['total_cost'] or 0

    # calculate the total fuel cost for all motorcycles owned by the user
    fuel_records = FuelRecord.objects.filter(
        motorcycle__owner=request.user
    )
    fuel_records_summary = fuel_records.aggregate(
        total_cost=Sum('total_cost')
    )
    total_fuel_records_cost = fuel_records_summary['total_cost'] or 0

    # calculate the total fuel volume for all motorcycles owned by the user
    fuel_volume_summary = fuel_records.aggregate(
        fuel_volume=Sum(
            ExpressionWrapper(
                F('total_cost') / F('price_per_liter'),
                output_field=DecimalField(max_digits=18, decimal_places=6),
            )
        )
    )

    total_fuel_volume = round(fuel_volume_summary['fuel_volume'] or 0, 3)

    activities = Activity.objects.filter(owner=request.user)
    total_activity_cost = activities.aggregate(
        total=Sum('cost')
    )['total'] or Decimal('0')

    monthly_activity_summary = activities.filter(
        cost__isnull=False
    ).annotate(
        month=TruncMonth('date')
    ).values(
        'month'
    ).annotate(
        monthly_cost=Sum('cost')
    ).values_list(
        'monthly_cost',
        flat=True
    )

    average_monthly_activity_cost = (
        sum(monthly_activity_summary, Decimal('0')) /
        len(monthly_activity_summary)
        if monthly_activity_summary
        else Decimal('0')
    )

    # Last year maintenance cost
    today = timezone.localdate()

    current_year = today.year

    start_of_last_year = date(current_year - 1, 1, 1)
    start_of_this_year = date(current_year, 1, 1)

    last_year_maintenance_cost = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user,
        maintenance_date__gte=start_of_last_year,
        maintenance_date__lt=start_of_this_year
    ).aggregate(
        total=Sum(maintenance_total_cost_expression())
    )['total'] or Decimal('0')

    modifications = Modification.objects.filter(owner=request.user)
    modification_cost_expression = ExpressionWrapper(
        Coalesce(F('parts_cost'), Value(Decimal('0.00')))
        + Coalesce(F('labor_cost'), Value(Decimal('0.00'))),
        output_field=DecimalField(max_digits=11, decimal_places=2),
    )

    total_modification_cost = modifications.aggregate(
        total=Sum(modification_cost_expression)
    )['total'] or Decimal('0')

    yearly_modification_summary = modifications.annotate(
        year=TruncYear('modification_date')
    ).values(
        'year'
    ).annotate(
        yearly_cost=Sum(modification_cost_expression)
    ).values_list(
        'yearly_cost',
        flat=True
    )

    average_yearly_modification_cost = (
        sum(yearly_modification_summary, Decimal('0')) /
        len(yearly_modification_summary)
        if yearly_modification_summary
        else Decimal('0')
    )

    last_year_modification_cost = modifications.filter(
        modification_date__gte=start_of_last_year,
        modification_date__lt=start_of_this_year,
    ).aggregate(
        total=Sum(modification_cost_expression)
    )['total'] or Decimal('0')

    # Average yearly maintence cost
    yearly_maintenance_summary = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user
    ).annotate(
        year=TruncYear('maintenance_date')
    ).values(
        'year'
    ).annotate(
        yearly_cost=Sum(maintenance_total_cost_expression())
    ).values_list(
        'yearly_cost',
        flat=True
    )

    average_yearly_maintenance_cost = (
        sum(yearly_maintenance_summary, Decimal('0')) /
        len(yearly_maintenance_summary)
        if yearly_maintenance_summary
        else Decimal('0')
    )

    # Last month fuel cost

    first_day_of_this_month = date(today.year, today.month, 1)

    last_day_of_last_month = (
        first_day_of_this_month - timedelta(days=1)
    )

    start_of_last_month = date(
        last_day_of_last_month.year,
        last_day_of_last_month.month,
        1
    )

    last_month_fuel_cost = FuelRecord.objects.filter(
        motorcycle__owner=request.user,
        refueling_date__gte=start_of_last_month,
        refueling_date__lt=first_day_of_this_month
    ).aggregate(
        total=Sum('total_cost')
    )['total'] or Decimal('0')

    last_month_activity_cost = activities.filter(
        date__gte=start_of_last_month,
        date__lt=first_day_of_this_month,
    ).aggregate(
        total=Sum('cost')
    )['total'] or Decimal('0')

    # Monthly fuel average cost 
    
    monthly_fuel_summary = FuelRecord.objects.filter(
        motorcycle__owner=request.user
    ).annotate(
        month=TruncMonth('refueling_date')
    ).values(
        'month'
    ).annotate(
        monthly_cost=Sum('total_cost')
    ).values_list(
        'monthly_cost',
        flat=True
    )

    average_monthly_fuel_cost = (
        sum(monthly_fuel_summary, Decimal('0')) /
        len(monthly_fuel_summary)
        if monthly_fuel_summary
        else Decimal('0')
    )



    return render(request, 'dashboard/index.html', {
        'motorcycles': motorcycles,
        'total_motorcycles_owned': total_motorcycles_owned,
        'total_odometer': total_odometer,

        'total_maintenance_cost': total_maintenance_cost,
        'total_fuel_records_cost': total_fuel_records_cost,
        'total_fuel_volume': total_fuel_volume,
        'average_yearly_maintenance_cost': average_yearly_maintenance_cost,
        'last_year_maintenance_cost': last_year_maintenance_cost,

        'average_monthly_fuel_cost': average_monthly_fuel_cost,
        'last_month_fuel_cost': last_month_fuel_cost,
        'total_activity_cost': total_activity_cost,
        'average_monthly_activity_cost': average_monthly_activity_cost,
        'last_month_activity_cost': last_month_activity_cost,
        'total_modification_cost': total_modification_cost,
        'average_yearly_modification_cost': average_yearly_modification_cost,
        'last_year_modification_cost': last_year_modification_cost,
        })





@login_required
def fuel_records(request):
    user_fuel_records = FuelRecord.objects.filter(
        motorcycle__owner=request.user
    )

    fuel_volume_expression = ExpressionWrapper(
        F('total_cost') / F('price_per_liter'),
        output_field=DecimalField(max_digits=18, decimal_places=6),
    )

    yearly_fuel = user_fuel_records.annotate(
        year=ExtractYear('refueling_date')
    ).values(
        'year'
    ).annotate(
        yearly_volume=Sum(fuel_volume_expression),
        yearly_cost=Sum('total_cost'),
    ).order_by('year')

    yearly_fuel_by_motorcycle = user_fuel_records.annotate(
        refueling_year=ExtractYear('refueling_date')
    ).values(
        'motorcycle_id',
        'motorcycle__brand',
        'motorcycle__custom_brand',
        'motorcycle__model',
        'motorcycle__year',
        'refueling_year',
    ).annotate(
        yearly_volume=Sum(fuel_volume_expression),
        yearly_cost=Sum('total_cost'),
    ).order_by('motorcycle_id', 'refueling_year')

    brand_labels = dict(Motorcycle._meta.get_field('brand').choices)
    yearly_fuel_by_motorcycle_grouped = {}

    for record in yearly_fuel_by_motorcycle:
        motorcycle_id = record['motorcycle_id']

        if motorcycle_id not in yearly_fuel_by_motorcycle_grouped:
            brand = record['motorcycle__brand']
            brand_name = (
                record['motorcycle__custom_brand']
                if brand.lower() == 'other' and record['motorcycle__custom_brand']
                else brand_labels.get(brand.lower(), brand)
            )
            yearly_fuel_by_motorcycle_grouped[motorcycle_id] = {
                'brand': brand_name,
                'model': record['motorcycle__model'],
                'bike_year': record['motorcycle__year'],
                'yearly_fuel': [],
            }

        yearly_fuel_by_motorcycle_grouped[motorcycle_id]['yearly_fuel'].append({
            'year': record['refueling_year'],
            'volume': record['yearly_volume'],
            'cost': record['yearly_cost'],
        })

    fuel_by_motorcycle = Motorcycle.objects.filter(
        owner=request.user,
        fuel_records__isnull=False,
    ).annotate(
        total_fuel_volume=Sum(
            ExpressionWrapper(
                F('fuel_records__total_cost') / F('fuel_records__price_per_liter'),
                output_field=DecimalField(max_digits=18, decimal_places=6),
            )
        ),
        total_fuel_cost=Sum('fuel_records__total_cost'),
    ).order_by('year', 'brand', 'model')

    return render(request, 'dashboard/fuel_records.html', {
        'yearly_fuel': yearly_fuel,
        'fuel_by_motorcycle': fuel_by_motorcycle,
        'yearly_fuel_by_motorcycle': yearly_fuel_by_motorcycle_grouped,
    })


@login_required
def maintenance_records(request):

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
        total_cost=Sum(maintenance_total_cost_expression())
    )

    total_maintenance_cost = maintenance_summary['total_cost'] or 0


    # yearly maintenance expense for all motorcycles owned by the user
    yearly_maintenance = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user
    ).annotate(
        year=ExtractYear('maintenance_date')
    ).values(
        'year'
    ).annotate(
        yearly_total=Sum(maintenance_total_cost_expression())
    ).order_by('year')

    # yearly maintenance expense for each motorcycle owned by the user

    yearly_maintenance_per_motorcycle = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user
    ).annotate(
        year=ExtractYear('maintenance_date')
    ).values(
        'motorcycle__id', 'motorcycle__year', 'motorcycle__brand', 'motorcycle__model', 'year'
    ).annotate(
        yearly_total=Sum(maintenance_total_cost_expression())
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

    # Money spent on maintenance for each motorcycle owned by the user
    motorcycle_expenses = Motorcycle.objects.filter(
        owner=request.user
    ).annotate(
        total_cost=Sum(
            maintenance_total_cost_expression('maintenance_records__')
        )
    )



    return render(request, 'dashboard/maintenance_records.html', {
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
def activity_records(request):
    activities = Activity.objects.filter(owner=request.user)

    total_activity_cost = activities.aggregate(
        total=Sum('cost')
    )['total'] or Decimal('0')

    monthly_activity_costs = activities.annotate(
        month=TruncMonth('date')
    ).values(
        'month'
    ).annotate(
        total_cost=Sum('cost')
    ).order_by('month')

    today = timezone.localdate()
    first_day_of_this_month = date(today.year, today.month, 1)
    last_day_of_last_month = first_day_of_this_month - timedelta(days=1)
    first_day_of_last_month = date(
        last_day_of_last_month.year,
        last_day_of_last_month.month,
        1,
    )

    last_month_activity_cost = activities.filter(
        date__gte=first_day_of_last_month,
        date__lt=first_day_of_this_month,
    ).aggregate(
        total=Sum('cost')
    )['total'] or Decimal('0')

    return render(request, 'dashboard/activity_records.html', {
        'total_activity_cost': total_activity_cost,
        'monthly_activity_costs': monthly_activity_costs,
        'last_month_activity_cost': last_month_activity_cost,
        'last_month': first_day_of_last_month,
    })



@login_required
def modification_records(request):
    modifications = Modification.objects.filter(owner=request.user)

    modification_cost_expression = ExpressionWrapper(
        Coalesce(F('parts_cost'), Value(Decimal('0.00')))
        + Coalesce(F('labor_cost'), Value(Decimal('0.00'))),
        output_field=DecimalField(max_digits=11, decimal_places=2),
    )

    total_modification_cost = modifications.aggregate(
        total=Sum(modification_cost_expression)
    )['total'] or Decimal('0')

    yearly_modification_costs = modifications.annotate(
        year=ExtractYear('modification_date')
    ).values(
        'year'
    ).annotate(
        yearly_total=Sum(modification_cost_expression)
    ).order_by('year')

    motorcycle_modification_expenses = modifications.values(
        'motorcycle_id',
        'motorcycle__year',
        'motorcycle__brand',
        'motorcycle__custom_brand',
        'motorcycle__model',
    ).annotate(
        total_cost=Sum(modification_cost_expression)
    ).order_by(
        'motorcycle__year', 'motorcycle__brand', 'motorcycle__model'
    )

    yearly_modification_per_motorcycle = modifications.annotate(
        year=ExtractYear('modification_date')
    ).values(
        'motorcycle_id',
        'motorcycle__year',
        'motorcycle__brand',
        'motorcycle__custom_brand',
        'motorcycle__model',
        'year',
    ).annotate(
        yearly_total=Sum(modification_cost_expression)
    ).order_by(
        'motorcycle_id', 'year'
    )

    today = timezone.localdate()
    start_of_this_year = date(today.year, 1, 1)
    start_of_last_year = date(today.year - 1, 1, 1)
    last_year_modification_cost = modifications.filter(
        modification_date__gte=start_of_last_year,
        modification_date__lt=start_of_this_year,
    ).aggregate(
        total=Sum(modification_cost_expression)
    )['total'] or Decimal('0')

    brand_labels = dict(Motorcycle._meta.get_field('brand').choices)

    for motorcycle in motorcycle_modification_expenses:
        brand = motorcycle['motorcycle__brand']
        motorcycle['brand'] = (
            motorcycle['motorcycle__custom_brand']
            if brand.lower() == 'other' and motorcycle['motorcycle__custom_brand']
            else brand_labels.get(brand.lower(), brand)
        )

    expenses_by_motorcycle = {}
    for record in yearly_modification_per_motorcycle:
        motorcycle_id = record['motorcycle_id']

        if motorcycle_id not in expenses_by_motorcycle:
            brand = record['motorcycle__brand']
            brand_name = (
                record['motorcycle__custom_brand']
                if brand.lower() == 'other' and record['motorcycle__custom_brand']
                else brand_labels.get(brand.lower(), brand)
            )
            expenses_by_motorcycle[motorcycle_id] = {
                'brand': brand_name,
                'model': record['motorcycle__model'],
                'bike_year': record['motorcycle__year'],
                'yearly_expenses': [],
            }

        expenses_by_motorcycle[motorcycle_id]['yearly_expenses'].append({
            'year': record['year'],
            'total': record['yearly_total'],
        })

    return render(request, 'dashboard/modification_records.html', {
        'total_modification_cost': total_modification_cost,
        'yearly_modification_costs': yearly_modification_costs,
        'motorcycle_modification_expenses': motorcycle_modification_expenses,
        'expenses_by_motorcycle': expenses_by_motorcycle,
        'last_year_modification_cost': last_year_modification_cost,
        'last_year': today.year - 1,
    })



@login_required
def graphs(request):
    # -----------------------------------
    # Chart 1: Yearly expenses by category
    # -----------------------------------

    yearly_maintenance = MaintenanceRecord.objects.filter(
        motorcycle__owner=request.user
    ).annotate(
        year=ExtractYear('maintenance_date')
    ).values(
        'year'
    ).annotate(
        total=Sum(maintenance_total_cost_expression())
    )

    yearly_fuel = FuelRecord.objects.filter(
        motorcycle__owner=request.user
    ).annotate(
        year=ExtractYear('refueling_date')
    ).values(
        'year'
    ).annotate(
        total=Sum('total_cost')
    )

    yearly_activities = Activity.objects.filter(
        owner=request.user
    ).annotate(
        year=ExtractYear('date')
    ).values(
        'year'
    ).annotate(
        total=Sum('cost')
    )

    modification_cost_expression = ExpressionWrapper(
        Coalesce(F('parts_cost'), Value(Decimal('0.00')))
        + Coalesce(F('labor_cost'), Value(Decimal('0.00'))),
        output_field=DecimalField(max_digits=11, decimal_places=2),
    )

    yearly_modifications = Modification.objects.filter(
        owner=request.user
    ).annotate(
        year=ExtractYear('modification_date')
    ).values(
        'year'
    ).annotate(
        total=Sum(modification_cost_expression)
    )

    # Convert each queryset into a dictionary:
    # {year: total expense}
    maintenance_by_year = {
        item['year']: item['total'] or 0
        for item in yearly_maintenance
    }

    fuel_by_year = {
        item['year']: item['total'] or 0
        for item in yearly_fuel
    }

    activities_by_year = {
        item['year']: item['total'] or 0
        for item in yearly_activities
    }

    modifications_by_year = {
        item['year']: item['total'] or 0
        for item in yearly_modifications
    }

    # Combine the years represented across all expense categories.
    all_years = sorted(
        set(maintenance_by_year)
        | set(fuel_by_year)
        | set(activities_by_year)
        | set(modifications_by_year)
    )

    yearly_chart_data = []

    for year in all_years:
        yearly_chart_data.append({
            'year': year,
            'maintenance': maintenance_by_year.get(year, 0),
            'fuel': fuel_by_year.get(year, 0),
            'activities_gear': activities_by_year.get(year, 0),
            'modifications': modifications_by_year.get(year, 0),
        })








    # -----------------------------------
    # Chart 2: Expenses by motorcycle
    # -----------------------------------

    motorcycles = Motorcycle.objects.filter(
        owner=request.user
    )

    # Calculate maintenance expenses separately
    maintenance_by_motorcycle = {
        item['motorcycle_id']: item['total'] or 0
        for item in MaintenanceRecord.objects.filter(
            motorcycle__owner=request.user
        ).values(
            'motorcycle_id'
        ).annotate(
            total=Sum(maintenance_total_cost_expression())
        )
    }

    # Calculate fuel expenses separately
    fuel_by_motorcycle = {
        item['motorcycle_id']: item['total'] or 0
        for item in FuelRecord.objects.filter(
            motorcycle__owner=request.user
        ).values(
            'motorcycle_id'
        ).annotate(
            total=Sum('total_cost')
        )
    }

    modifications_by_motorcycle = {
        item['motorcycle_id']: item['total'] or 0
        for item in Modification.objects.filter(
            owner=request.user
        ).values(
            'motorcycle_id'
        ).annotate(
            total=Sum(modification_cost_expression)
        )
    }

    motorcycle_chart_data = []

    for motorcycle in motorcycles:
        brand_name = (
            motorcycle.custom_brand
            if motorcycle.brand == 'other'
            else motorcycle.get_brand_display()
        )

        motorcycle_chart_data.append({
            'label': f'{brand_name} {motorcycle.model} ({motorcycle.year})',
            'maintenance': maintenance_by_motorcycle.get(motorcycle.id, 0),
            'fuel': fuel_by_motorcycle.get(motorcycle.id, 0),
            'modifications': modifications_by_motorcycle.get(motorcycle.id, 0),
        })

    return render(request, 'dashboard/graphs.html', {
        'yearly_chart_data': yearly_chart_data,
        'motorcycle_chart_data': motorcycle_chart_data,
    })

