import django_filters
from astrologerprofile.models import AstrologerProfile
from userprofile.models import UserProfile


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
    user = django_filters.CharFilter(field_name='user__first_name', lookup_expr='icontains')
    phone_number = django_filters.CharFilter(field_name='user__phone_no', lookup_expr='icontains')

    class Meta:
        model = AstrologerProfile
        fields = ['category_name','language', 'specialization','country','celebrity','top_choice','rising_star',
                  'gender','call','chat','emergency_chat','emergency_call','user','phone_no']
        

class UserProfileFilter(django_filters.FilterSet):
    # Example filter for the city field
    full_name = django_filters.CharFilter(field_name='full_name', lookup_expr='icontains')
    phone_number = django_filters.CharFilter(field_name='user__phone_no', lookup_expr='icontains')

    class Meta:
        model = UserProfile
        fields = ['full_name','phone_no']