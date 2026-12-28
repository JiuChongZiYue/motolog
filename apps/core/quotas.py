QUOTA_LIMITS = {
    'motorcycles_per_user': 15,
    'maintenance_per_motorcycle': 500,
    'fuel_per_motorcycle': 5000,
    'modifications_per_motorcycle': 100,
    'activities_per_user': 2000,
}

# QUOTA_LIMITS = {
#     'motorcycles_per_user': 3,
#     'maintenance_per_motorcycle': 2,
#     'fuel_per_motorcycle': 2,
#     'modifications_per_motorcycle': 2,
#     'activities_per_user': 2,
# }

def check_quota(current_count, quota_name):
    limit = QUOTA_LIMITS[quota_name]

    print (current_count < limit)

    return current_count < limit


def get_quota_status(current_count, quota_name):
    limit = QUOTA_LIMITS[quota_name]

    return {
        'used': current_count,
        'limit': limit,
        'remaining': max(0, limit - current_count),
        'allowed': current_count < limit,
    }


def get_motorcycle_quota(user):
    from apps.garage.models import Motorcycle

    current_count = Motorcycle.objects.filter(
        owner=user
    ).count()

    return get_quota_status(
        current_count,
        'motorcycles_per_user'
    )


def get_maintenance_quota(motorcycle):
    from apps.records.models import MaintenanceRecord

    current_count = MaintenanceRecord.objects.filter(
        motorcycle=motorcycle
    ).count()

    return get_quota_status(
        current_count,
        'maintenance_per_motorcycle'
    )


def get_fuel_quota(motorcycle):
    from apps.fuel.models import FuelRecord

    current_count = FuelRecord.objects.filter(
        motorcycle=motorcycle
    ).count()

    return get_quota_status(
        current_count,
        'fuel_per_motorcycle'
    )


def get_modification_quota(motorcycle):
    from apps.modifications.models import Modification

    current_count = Modification.objects.filter(
        motorcycle=motorcycle,
        owner=motorcycle.owner,
    ).count()

    return get_quota_status(
        current_count,
        'modifications_per_motorcycle'
    )


def get_activity_quota(user):
    from apps.activities.models import Activity

    current_count = Activity.objects.filter(
        owner=user
    ).count()

    return get_quota_status(
        current_count,
        'activities_per_user'
    )
