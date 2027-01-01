import requests
import statistics
from datetime import datetime
import json
cities = {
    'Houston': {
        'latitude': 29.7604,
        'longitude': -95.3698,
        'timezone': 'America/Chicago'
    },
    'Chicago': {
        'latitude': 41.8781,
        'longitude': -87.6298,
        'timezone': 'America/Chicago'
    },
    'New York': {
        'latitude': 40.7128,
        'longitude': -74.0060,
        'timezone': 'America/New_York'
    }
}
api_url = 'https://api.open-meteo.com/v1/forecast'
def extract_info(api_endpoint, timeout_time, latitude, longitude, timezone):
    hourly_weather = []
    params = { 'latitude': latitude, 'longitude': longitude, 'hourly': ['temperature_2m', 'relative_humidity_2m', 'wind_speed_10m'], 'timezone': timezone}
    try:
        response = requests.get(api_endpoint, params=params, timeout=timeout_time)
        response.raise_for_status()
        data_dict = response.json()
        #print(f'Status code: {response.status_code}')
        #print(data_dict)
        if 'hourly' not in data_dict:
            raise KeyError("API response is missing 'hourly' weather data.")
        elif 'hourly_units' not in data_dict:
            raise KeyError("API response is missing 'hourly_units' weather data.")
        else:
            hourly_conditions = data_dict['hourly']
            hourly_conditions_unit = data_dict['hourly_units']
            
        try:
            temp_2ms = hourly_conditions['temperature_2m']
            humidities = hourly_conditions['relative_humidity_2m']
            wind_speeds = hourly_conditions['wind_speed_10m']
            times = hourly_conditions['time']
            temp_2m_unit = hourly_conditions_unit['temperature_2m']
            humidity_unit = hourly_conditions_unit['relative_humidity_2m']
            wind_speed_unit = hourly_conditions_unit['wind_speed_10m']
            #time_unit = hourly_conditions_unit['time']
        except KeyError:
            raise KeyError('Missing Key')
        
        
        for temp in temp_2ms:
            if temp is None:
                raise ValueError('No temperature in list')
        for humidity in humidities:
            if humidity is None:
                raise ValueError('No humidity in list')
        for time in times:
            if time is None:
                raise ValueError('No time in list')
        for wind_speed in wind_speeds:
            if wind_speed is None:
                raise ValueError('No wind speed in list')

        dt_list = []
        for time in times:
            dt = datetime.fromisoformat(time) 
            formatted_dt = dt.strftime('%m/%d/%Y %I:%M %p')
            dt_list.append(formatted_dt)
        if len(dt_list) == len(temp_2ms) == len(humidities) == len(wind_speeds):
            for temp, time, humidity, wind_speed in zip(temp_2ms, dt_list, humidities, wind_speeds):
                hourly_report = {'time': time, 'temp': temp, 'humidity': humidity, 'wind_speed': wind_speed}
                hourly_weather.append(hourly_report)
        else:
            raise ValueError('length are not equal')            

    except requests.exceptions.HTTPError as e:
        print(f'HTTP error occurred: {e}')
    except requests.exceptions.RequestException as e:
        print(f'Connection or request error: {e}')
    except KeyError as e:
        print(e)
    except ValueError as e:
        print(e) 
    else:
        for report in hourly_weather:
            report_time = report['time']
            report_temp = report['temp']
            report_humidity = report['humidity']
            report_wind_speed = report['wind_speed']
        temp_from_report = []
        humidity_from_report = []
        wind_speed_from_report = []
        for weather in hourly_weather:
            temp_from_report.append(weather['temp'])
            humidity_from_report.append(weather['humidity'])
            wind_speed_from_report.append(weather['wind_speed'])
        return temp_from_report, humidity_from_report, wind_speed_from_report, hourly_weather
 
class Calc:   
    def __init__(self, data):
        if not data:
            raise statistics.StatisticsError('Your list was empty')
        mean = round(statistics.mean(data), 2)
        self.mean = mean
        median = round(statistics.median(data), 2)
        self.median = median
        max_data = max(data)
        self.max_data = max_data
        min_data = min(data)
        self.min_data = min_data
        stdev_data = round(statistics.pstdev(data), 2)
        self.stdev_data = stdev_data
    def stat_info(self):
        return {'mean': self.mean, 'median': self.median, 'maximum': self.max_data, 'minimum': self.min_data, 'standard_deviation': self.stdev_data}
    


def stat_report(temps, humidities, wind_speeds):
    return {
        'Temp': Calc(temps).stat_info(),
        'Humidity': Calc(humidities).stat_info(),
        'Wind_speed': Calc(wind_speeds).stat_info(),
    }



def compare_cities():
    weather_data = {}
    all_cities_dict = {}
    for city, coordinates in cities.items():
        timezone = coordinates['timezone']
        latitude = coordinates['latitude']
        longitude = coordinates['longitude']
        data = extract_info(api_url, 10, latitude, longitude, timezone)
        if data is not None:
            temps, humidities, wind_speeds, hourly_weather = data
            stats = stat_report(temps, humidities, wind_speeds)
            weather_data[city] = {'hourly_weather': hourly_weather,'stats': stats}
    return weather_data



class WeatherAnalyzer:
    def __init__(self, weather_data):
        self.weather_data = weather_data

    def highest_temperature(self):
        max_temp = -1000
        for city, weather in self.weather_data.items():
            average_temp = weather['stats']['Temp']['mean']
            if average_temp > max_temp:
                max_temp = average_temp
                max_city = city
        return {max_city: max_temp}
    def lowest_temperature(self):
        min_temp = 1000
        for city, weather in self.weather_data.items():
            average_temp = weather['stats']['Temp']['mean']
            if average_temp < min_temp:
                min_temp = average_temp
                min_city = city
        return {min_city: min_temp}
    def get_city_stats(self, city):
        temp_list = []
        humidity_list = []
        wind_speed_list = [] 
        hourly_weather = self.weather_data[city]['hourly_weather']
        for weather in hourly_weather:
            temp_list.append(weather['temp'])
            humidity_list.append(weather['humidity'])
            wind_speed_list.append(weather['wind_speed'])
        temp_stats = Calc(temp_list).stat_info()
        humidity_stats = Calc(humidity_list).stat_info()
        wind_speed_stats = Calc(wind_speed_list).stat_info()
        return {city: {'temp': temp_stats, 'humdity': humidity_stats, 'wind_speed': wind_speed_stats}}
    
    def temperature_difference(self):
        highest_temperature = self.highest_temperature()
        highest_temp = highest_temperature.values()
        lowest_temperature = self.lowest_temperature()
        lowest_temp = lowest_temperature.values()
        for temps in highest_temp:
            high_temp = temps
        for temps in lowest_temp:
            low_temp = temps
        difference = high_temp - low_temp
        return round(difference, 3)
        


            
data = compare_cities()
analyzer = WeatherAnalyzer(data)

city = input('Select a city: ').title()
while city not in data:
        print('Try again. City must be houston, chicago, or new york.')
        city = input('Select a city: ').title()
stats = analyzer.get_city_stats(city)
print(stats)


print(analyzer.highest_temperature())
print(analyzer.lowest_temperature())
print(f'The temperature difference is {analyzer.temperature_difference()}C°')





def save_data(data):
    try:
        with open('weather.json', 'r') as file:
            load = json.load(file)

    except FileNotFoundError:
        first_data = {city: [weather] for city, weather in data.items()}
        with open('weather.json', 'w') as file:
            json.dump(first_data, file, indent=4)
            return 

    for city, weather in data.items():
        if city in load:
            load[city].append(weather)
        else:
            load[city] = [weather]
    with open('weather.json', 'w') as file:
        json.dump(load, file, indent=4)

                
save_data(data)


def load_data():
    with open('weather.json', 'r') as file:
        count = 0
        record_dict = {}
        load = json.load(file)
        user_input = input('Select your city: ').title() 
        while user_input not in load:
            print('City not found. Please select Houston, Chicago, or New York.')
            user_input = input('Select your city: ').title() 

        for city, weather in load.items():
            if city == user_input:
                for w in weather:
                    count += 1
                    city_record = city                        
                    stat = w['stats']
                    average_temp = stat['Temp']['mean']
                    average_humidity = stat['Humidity']['mean']
                    average_wind_speed = stat['Wind_speed']['mean']
                    record_dict[f'Record {count}'] = average_temp
                    print(f'Record {count}: \nAverage Temperature: {average_temp}C° \nAverage Humidity: {average_humidity}% \nAverage Wind Speed: {average_wind_speed}km/h')
        max_record = max(record_dict, key=record_dict.get)            
        max_temp = max(record_dict.values())
        print(f'The record with the highest temperature is {max_record} and it is {max_temp}C°.')
        min_record = min(record_dict, key=record_dict.get)
        min_temp = min(record_dict.values())
        print(f'The record with the lowest temperature is {min_record} and it is {min_temp}C°.')
        print(f'{city_record} has {count} records.')

                        

load_data()