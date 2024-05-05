import requests
from .models import ApiTokenTemp
from datetime import datetime

def get_auth():
    data = ApiTokenTemp.objects.all().last()
    time_difference = datetime.now() - data.updated_at

    if time_difference > timedelta(hours=1):
        url = "https://api.prokerala.com/token"

        payload = 'grant_type=client_credentials&client_id=6265a699-dd85-4980-8e0a-036c8d7ad88e&client_secret=dQiPvJfH7lrIJ8I74gC0dcvmeINmWbZ29eCQFfyZ'
        headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
        }

        response = requests.request("POST", url, headers=headers, data=payload)
        data.token = response.json['access_token']

        # Save the updated object back to the database
        data.save()

    return data.access_token

def get_daily_prediction(token, sign):
    url = f"https://api.prokerala.com/v2/horoscope/daily/?datetime={datetime.now().strftime('%Y-%m-%dT%H:%M:%S%z')}&sign={sign}"

    payload = {}
    headers = {
    'Authorization': f'Bearer {token}'
    }

    response = requests.request("GET", url, headers=headers, data=payload)

    return response.json
