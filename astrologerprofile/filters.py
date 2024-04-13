import django_filters
from .models import AstrologerProfile

class AstrologerProfileFilter(django_filters.FilterSet):
    # Example filter for the city field
    category_name = django_filters.CharFilter(field_name='category_names__category_name',lookup_expr='exact')
    language = django_filters.CharFilter(field_name='language',lookup_expr='icontains')
    specialization = django_filters.CharFilter(field_name='specialization',lookup_expr='exact')
    country = django_filters.CharFilter(field_name='country',lookup_expr='exact')
    celebrity = django_filters.BooleanFilter(field_name='top_astrologer__celebrity',lookup_expr='exact')
    top_choice = django_filters.BooleanFilter(field_name='top_astrologer__top_choice',lookup_expr='exact')
    rising_star = django_filters.BooleanFilter(field_name='top_astrologer__rising_star',lookup_expr='exact')

    ordering = django_filters.OrderingFilter(
        fields=(
            ('years_of_experience', 'years_of_experience'),
        )
    )

    class Meta:
        model = AstrologerProfile
        fields = ['category_name','language', 'specialization','country','celebrity','top_choice','rising_star']