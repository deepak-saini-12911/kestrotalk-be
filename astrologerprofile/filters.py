import django_filters
from .models import AstrologerProfile

class AstrologerProfileFilter(django_filters.FilterSet):
    # Example filter for the city field
    category_name = django_filters.CharFilter(field_name='category_names__category_name',lookup_expr='icontains')
    language = django_filters.CharFilter(field_name='language',lookup_expr='exact')
    specialization = django_filters.CharFilter(field_name='specialization',lookup_expr='icontains')
    gender = django_filters.CharFilter(field_name='gender',lookup_expr='exact')
    country = django_filters.CharFilter(field_name='country',lookup_expr='exact')
    celebrity = django_filters.BooleanFilter(field_name='top_astrologer__celebrity',lookup_expr='exact')
    chat = django_filters.BooleanFilter(field_name='chat',lookup_expr='exact')
    call = django_filters.BooleanFilter(field_name='call',lookup_expr='exact')
    emergency_call = django_filters.BooleanFilter(field_name='emergency_call',lookup_expr='exact')
    emergency_chat = django_filters.BooleanFilter(field_name='emergency_chat',lookup_expr='exact')
    top_choice = django_filters.BooleanFilter(field_name='top_astrologer__top_choice',lookup_expr='exact')
    rising_star = django_filters.BooleanFilter(field_name='top_astrologer__rising_star',lookup_expr='exact')
    rating = django_filters.NumberFilter(field_name='astrologer_reviews__rating', lookup_expr='exact')

    # ordering = django_filters.OrderingFilter(
    #     fields=(
    #         ('years_of_experience', 'years_of_experience'),
    #         ('total_number_of_orders', 'total_number_of_orders'),
    #         ('charges_per_min', 'charges_per_min'),
    #          ('rating', 'rating'),  # Add 'rating' to the ordering fields
            
    #     )
    # )

    class Meta:
        model = AstrologerProfile
        fields = ['category_name','language', 'specialization','country','celebrity','top_choice','rising_star',
                  'gender','call','chat','emergency_chat','emergency_call']