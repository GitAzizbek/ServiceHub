import django_filters
from .models import OrderModel, Payment


class OrderFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(method="filter_by_status")

    class Meta:
        model = OrderModel
        fields = '__all__'

    def filter_by_status(self, queryset, name, value):
        return queryset.filter(status=value)