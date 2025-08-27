import django_filters
from .models import ServiceModel


class ServiceFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(method="filter_by_name")
    from_price = django_filters.CharFilter(method="filter_by_from_price")
    to_price = django_filters.CharFilter(method="filter_by_to_price")

    class Meta:
        model = ServiceModel
        fields = ['name', 'from_price', 'to_price']

    def filter_by_name(self, queryset, name, value):
        return queryset.filter(name__icontains = value)
    
    def filter_by_from_price(self, queryset, name, value):
        return queryset.filter(price__lte = value)
    
    def filter_by_name(self, queryset, name, value):
        return queryset.filter(price__gte = value)