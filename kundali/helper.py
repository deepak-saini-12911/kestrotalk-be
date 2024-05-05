import requests
from .models import ApiTokenTemp
from datetime import datetime, timedelta, timezone
from .serializer import ApiTokenTempSerializers
import pytz

def get_auth():
    print("here")
    data = ApiTokenTemp.objects.all().last()
    if data:
        data_updated_at = data.updated_at.replace(tzinfo=pytz.UTC)
        time_difference = datetime.now(pytz.UTC) - data_updated_at
    else:
        time_difference = timedelta(hours=2)

    if time_difference > timedelta(hours=1):
        url = "https://api.prokerala.com/token"

        payload = 'grant_type=client_credentials&client_id=6265a699-dd85-4980-8e0a-036c8d7ad88e&client_secret=dQiPvJfH7lrIJ8I74gC0dcvmeINmWbZ29eCQFfyZ'
        headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
        }

        response = requests.request("POST", url, headers=headers, data=payload)
        if data:
            data.token = response.json()['access_token']
            data.save()
            token = data.token
        else:
            data = ApiTokenTempSerializers(data={"token":response.json()['access_token']})
            if data.is_valid():
                data.save()
            token = data.data['token']
    else:
        token = data.token
    return token

def get_daily_prediction(token, sign, day):
    # Get current datetime
    if day.lower()=='today':
        current_datetime = datetime.now()
    elif day.lower()=='yesterday':
        current_datetime = datetime.now() - timedelta(days=1)
    elif day.lower()=="tomorrow":
        current_datetime = datetime.now() + timedelta(days=1)

    # Format the datetime without timezone offset
    formatted_datetime = current_datetime.strftime('%Y-%m-%dT%H:%M:%S')
    # Get the timezone offset
    offset = current_datetime.astimezone().strftime('%z')
    offset_without_colon = "%2B"+offset[1:3] + offset[3:]

    # Add the timezone offset to the formatted datetime
    formatted_datetime_with_offset = formatted_datetime + offset_without_colon
    url = f"https://api.prokerala.com/v2/horoscope/daily/?datetime={formatted_datetime_with_offset}&sign={sign}"

    payload = {}
    headers = {
        'Authorization': f'Bearer {token}'
    }

    response = requests.request("GET", url, headers=headers, data=payload)
    try:
        return response.json()['data']
    except:
        return response.json()['errors']


def get_birth_details(token, ayanamsa, coordinates, brithtime, timezone):

    # Get the timezone offset
    offset_without_colon = "%2B"+timezone[1:3] + timezone[3:]

    # Add the timezone offset to the formatted datetime
    formatted_datetime_with_offset = brithtime + offset_without_colon

    url = f"https://api.prokerala.com/v2/astrology/birth-details?ayanamsa={ayanamsa}&coordinates={coordinates}&datetime={formatted_datetime_with_offset}&la=en"

    payload = {}
    headers = {
        'Authorization': f'Bearer {token}'
    }

    response = requests.request("GET", url, headers=headers, data=payload)

    return response.json()
