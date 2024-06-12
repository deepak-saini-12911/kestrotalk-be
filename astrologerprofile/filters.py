import django_filters
from .models import AstrologerProfile,TopAstrologer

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

    

    class Meta:
        model = AstrologerProfile
        fields = ['category_name','language', 'specialization','country','celebrity','top_choice','rising_star',
                  'gender','call','chat','emergency_chat','emergency_call']
        


class AstrologerProfileTopFilter(django_filters.FilterSet):
    celebrity = django_filters.BooleanFilter()
    top_choice = django_filters.BooleanFilter()
    rising_star = django_filters.BooleanFilter()
    payment_done = django_filters.BooleanFilter()
    price_celebrity = django_filters.NumberFilter(field_name='price__price_celebrity', lookup_expr='icontains')
    price_top_choice = django_filters.NumberFilter(field_name='price__price_top_choice', lookup_expr='icontains')
    price_rising_star = django_filters.NumberFilter(field_name='price__price_rising_star', lookup_expr='icontains')
    created_at_gte = django_filters.DateFilter(field_name='from_date', lookup_expr='gte')
    created_at_lte = django_filters.DateFilter(field_name='to_date', lookup_expr='lte')
    astrologer_name = django_filters.CharFilter(method='filter_by_astrologer_name')
    def filter_by_astrologer_name(self, queryset, name, value):
        return queryset.filter(astrologerprofile__name__icontains=value) if value else queryset

    class Meta:
        model = TopAstrologer
        fields = ['celebrity', 'top_choice', 'rising_star', 'payment_done', 'created_at_gte', 'created_at_lte','price_celebrity','price_top_choice','price_rising_star','astrologer_name']