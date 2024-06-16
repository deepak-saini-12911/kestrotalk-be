import requests
from .models import ApiTokenTemp
from datetime import datetime, timedelta, timezone
from .serializer import ApiTokenTempSerializers
import pytz
import json
import base64
# import fitz  # PyMuPDF
# import cv2

zordic = {"Aries":1, "Taurus":2, "Gemini":3, "Cancer":4, "Leo":5, "Virgo":6, "Libra":7, "Scorpio":8, "Sagittarius":9, "Capricorn":10, "Aquarius":11, "Pisces":12}
api_key = "066c3ec4-d221-5190-9065-d4f3f812e42f"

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

        payload = 'grant_type=client_credentials&client_id=8b96a86a-187d-47a5-b75d-01c37ad9a8a6&client_secret=ngNZv7gk8xrl237H7BEB7v5qPqtXolWy1XtkgIfL'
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

def get_daily_prediction(sign, day):
    # Get current datetime
    if day.lower()=='today':
        current_datetime = datetime.today().date()
    elif day.lower()=='yesterday':
        current_datetime = datetime.today().date() - timedelta(days=1)
    elif day.lower()=="tomorrow":
        current_datetime = datetime.today().date() + timedelta(days=1)

    # Format the datetime without timezone offset
    formatted_datetime = current_datetime.strftime('%d-%m-%Y').replace('-',"%2F")
    # Get the timezone offset
    # offset = current_datetime.astimezone().strftime('%z')
    # offset_without_colon = "%2B"+offset[1:3] + offset[3:]

    # Add the timezone offset to the formatted datetime
    # formatted_datetime_with_offset = formatted_datetime #+ offset_without_colon
    url = f"https://api.vedicastroapi.com/v3-json/prediction/daily-sun?zodiac={zordic[sign.capitalize()]}&date={formatted_datetime}&show_same=true&api_key={api_key}&lang=en&split=true&type=big"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)

    try:
        return response.json()['response']
    except:
        return response.json()['response']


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


def match_north(boy_dob, boy_tob, boy_tz, boy_lat, boy_long, girl_dob, girl_tob, girl_tz, girl_lat, girl_long, zone):
    boy_dob = boy_dob.replace('-',"%2F")
    boy_tob = boy_tob.replace(':',"%3A")

    girl_dob = girl_dob.replace('-',"%2F")
    girl_tob = girl_tob.replace(':',"%3A")

    if zone.lower()=='north':
        url = f"https://api.vedicastroapi.com/v3-json/matching/ashtakoot-with-astro-details?boy_dob={boy_dob}&boy_tob={boy_tob}&boy_tz={boy_tz}&boy_lat={boy_lat}&boy_lon={boy_long}&girl_dob={girl_dob}&girl_tob={girl_tob}&girl_tz={girl_tz}&girl_lat={girl_lat}&girl_lon={girl_long}&api_key={api_key}&lang=en"
    elif zone.lower()=='south':
        url = f"https://api.vedicastroapi.com/v3-json/matching/dashakoot-with-astro-details?boy_dob={boy_dob}&boy_tob={boy_tob}&boy_tz={boy_tz}&boy_lat={boy_lat}&boy_lon={boy_long}&girl_dob={girl_dob}&girl_tob={girl_tob}&girl_tz={girl_tz}&girl_lat={girl_lat}&girl_lon={girl_long}&api_key={api_key}&lang=en"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)
    print(response.json())
    return response.json()['response']

def ext_horoscope(dob,tob,tz,lat,lon):
    dob = dob.replace('-',"%2F")
    tob = tob.replace(':',"%3A")

    url = f"https://api.vedicastroapi.com/v3-json/extended-horoscope/extended-kundli-details?dob={dob}&tob={tob}&lat={lat}&lon={lon}&tz={tz}&api_key={api_key}&lang=en"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)
    return response.json()

def planet_details(dob,tob,tz,lat,lon):
    dob = dob.replace('-',"%2F")
    tob = tob.replace(':',"%3A")

    url = f"https://api.vedicastroapi.com/v3-json/horoscope/planet-details?dob={dob}&tob={tob}&lat={lat}&lon={lon}&tz={tz}&api_key={api_key}&lang=en"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)
    return response.json()

def nakshatra_vatuDetails(nakshatra):
    url = f"https://api.vedicastroapi.com/v3-json/utilities/nakshatra-vastu-details?lang=en&nakshatra={nakshatra}&api_key={api_key}"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)
    
    return response.json()

def numerology(name, date):
    date = date.replace('-',"%2F")

    url = f"https://api.vedicastroapi.com/v3-json/prediction/numerology?name={name}&date={date}&api_key={api_key}&lang=en"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)

    return response.json()

def panchang(date,tz,time,lat,lon, pangtype):
    date = date.replace('-',"%2F")
    time = time.replace(':',"%3A")

    if pangtype=="monthly":
        url = f"https://api.vedicastroapi.com/v3-json/panchang/monthly-panchang?api_key={api_key}&date={date}&tz={tz}&lat={lat}&lon={lon}&time={time}&lang=en"
    else:
        url = f"https://api.vedicastroapi.com/v3-json/panchang/panchang?api_key={api_key}&date={date}&tz={tz}&lat={lat}&lon={lon}&time={time}&lang=en"
    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)
    print(response.text)
    return response.json()

def get_lat_long(city, state, country):
    # Concatenate location string
    location_str = f"{city}, {state}, {country}"

    # Define the URL for the Nominatim API
    url = f"https://nominatim.openstreetmap.org/search?format=json&q={location_str}"
    headers = {"User-Agent": "MyGeolocationApp/1.0"}

    # Make a GET request to the API
    response = requests.get(url, headers=headers)
    data = response.json()

    # Extract latitude and longitude from the response
    if data:
        lat = data[0]['lat']
        lon = data[0]['lon']
        return lat,lon
    else:
        return ""

def mangaldosh(dob, tob, lat, lon, tz):
    dob = dob.replace('-',"%2F")
    tob = tob.replace(':',"%3A")

    url = f"https://api.vedicastroapi.com/v3-json/dosha/mangal-dosh?dob={dob}&tob={tob}&lat={lat}&lon={lon}&tz={tz}&api_key={api_key}&lang=en"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)

    return response.json()

def kaalsarpdosh(dob, tob, lat, lon, tz):
    dob = dob.replace('-',"%2F")
    tob = tob.replace(':',"%3A")

    url = f"https://api.vedicastroapi.com/v3-json/dosha/kaalsarp-dosh?dob={dob}&tob={tob}&lat={lat}&lon={lon}&tz={tz}&api_key={api_key}&lang=en"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)

    return response.json()

def manglikdosh(dob, tob, lat, lon, tz):
    dob = dob.replace('-',"%2F")
    tob = tob.replace(':',"%3A")

    url = f"https://api.vedicastroapi.com/v3-json/dosha/manglik-dosh?dob={dob}&tob={tob}&lat={lat}&lon={lon}&tz={tz}&api_key={api_key}&lang=en"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)

    return response.json()

def pitradosh(dob, tob, lat, lon, tz):
    dob = dob.replace('-',"%2F")
    tob = tob.replace(':',"%3A")

    url = f"https://api.vedicastroapi.com/v3-json/dosha/pitra-dosh?dob={dob}&tob={tob}&lat={lat}&lon={lon}&tz={tz}&api_key={api_key}&lang=en"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)

    return response.json()

def papasamya(dob, tob, lat, lon, tz):
    dob = dob.replace('-',"%2F")
    tob = tob.replace(':',"%3A")

    url = f"https://api.vedicastroapi.com/v3-json/dosha/papasamaya?dob={dob}&tob={tob}&lat={lat}&lon={lon}&tz={tz}&api_key={api_key}&lang=en"

    payload = {}
    headers = {}

    response = requests.request("GET", url, headers=headers, data=payload)

    return response.json()

def get_pdf_horscope(name, gender, day, month, year, hour, mins, lat, lon):
    url = "https://pdf.astrologyapi.com/v1/basic_horoscope_pdf"

    payload = json.dumps({
    "name": name,
    "gender": gender,
    "day": day,
    "month": month,
    "year": year,
    "hour": hour,
    "min": mins,
    "lat": float(lat),
    "lon": float(lon),
    "language": "en",
    "tzone": 5.5,
    "place": "Delhi, India",
    "chart_style": "NORTH_INDIAN",
    "footer_link": "astrologyapi.com",
    "logo_url": "logo_url",
    "company_name": "Vedic Rishi Astro Solutions Pvt. Ltd.",
    "company_info": "Astrologer Conversation application",
    "domain_url": "https://jyotiish.com",
    "company_email": "mail@astrologyapi.com",
    "company_landline": "+91- 221232 22",
    "company_mobile": "+91 1212 1212 12"
    })

    # Replace 'your_username' and 'your_password' with the actual username and password
    username = '630280'
    password = '4a920b13fc70ddba1537818126ace0fabc1b290c'

    # Encode the username and password for basic auth
    auth_str = f"{username}:{password}"
    auth_bytes = auth_str.encode('utf-8')
    auth_b64 = base64.b64encode(auth_bytes).decode('utf-8')

    headers = {
    'Content-Type': 'application/json',
    'Authorization': f'Basic {auth_b64}'
    }

    response = requests.post(url, headers=headers, data=payload)

    print(response.text)
    return response.json()

def extract_chart_pages_from_pdf(pdf_url, inst_id):
    """
    Extracts pages containing charts from a PDF file and captures screenshots.

    Args:
    pdf_file_path (str): The path to the PDF file.
    output_folder (str): The folder where extracted screenshots will be saved.
    """
    # pdf_url = "http://ec2-52-58-178-221.eu-central-1.compute.amazonaws.com/pdfs/pdf-1465733471262.pdf"

    # Make a request to the URL
    response = requests.get(pdf_url)

    # Check if the request was successful
    if response.status_code == 200:
        # Write the PDF content to a file
        with open(media_path+"/downloaded_horoscope.pdf", "wb") as file:
            file.write(response.content)
        print("PDF downloaded successfully.")
    else:
        print(f"Failed to download PDF. Status code: {response.status_code}")

    doc = fitz.open(pdf_file_path)
    chart_pages = []
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        if "Chart" in page.get_text():
            image = page.get_pixmap()
            screenshot_path = f"{media_path}/chart_page_{page_num + 1}_{inst_id}.png"
            image.save(screenshot_path)
            chart_pages.append(screenshot_path)
    doc.close()
    return chart_pages

# def main():
#     pdf_file_path = input("Enter the path to the PDF file: ")
#     output_folder = input("Enter the folder to save extracted screenshots: ")
#     try:
#         chart_pages = extract_chart_pages_from_pdf(pdf_file_path, output_folder)
#         print("Screenshots captured successfully:")
#         for screenshot_path in chart_pages:
#             print(screenshot_path)
#     except Exception as e:
#         print("An error occurred:", e)

# if __name__ == "__main__":
#     main()
