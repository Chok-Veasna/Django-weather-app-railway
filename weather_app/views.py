from django.shortcuts import render, redirect
import requests
from .models import City
from django.contrib import messages


def home(request):
    API_KEY = 'f736b1dcfa18a5766b3beaeb6db8e1da'
    url = 'https://api.openweathermap.org/data/2.5/weather?q={}&units=metric&appid={}'

    # Handle form submission
    if request.method == 'POST':
        city_name = request.POST.get('city')

        if city_name:
            response = requests.get(url.format(city_name, API_KEY))
            data = response.json()

            if data.get('cod') == 200:
                city, created = City.objects.get_or_create(name=city_name)

                if created:
                    messages.success(request, f'{city_name} has been added successfully!')
                else:
                    messages.info(request, f'{city_name} already exists.')
            else:
                messages.error(request, f'City "{city_name}" not found.')
        else:
            messages.error(request, 'Please enter a city name.')

        return redirect('home')

    # Display weather for saved cities
    weather_data = []
    cities = City.objects.all()

    for city in cities:
        try:
            response = requests.get(url.format(city.name, API_KEY))
            data = response.json()

            if data.get('cod') == 200:
                city_weather = {
                    'city': city.name,
                    'temperature': data['main']['temp'],
                    'description': data['weather'][0]['description'],
                    'icon': data['weather'][0]['icon'],
                }
                weather_data.append(city_weather)
            else:
                city.delete()

        except requests.RequestException:
            print('Error connecting to weather API')

    context = {
        'weather_data': weather_data
    }

    return render(request, 'home.html', context)

