from factories.app_factory import create_app
import requests
from flask import jsonify

app = create_app()


API_KEY = "fd2a68cc4b3d7235e04c7437e4b6c9d2"


@app.route("/weather/<destination_name>")
def weather(destination_name):

    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={destination_name},Sri Lanka"
        f"&appid={API_KEY}"
        f"&units=metric"
    )


    response = requests.get(url)


    data = response.json()


    # Check API error
    if response.status_code != 200:

        return jsonify({
            "error": "Weather data not found",
            "message": data.get("message")
        }), 404



    weather_data = {

        "temperature": data["main"]["temp"],

        "humidity": data["main"]["humidity"],

        "weather": data["weather"][0]["description"]

    }


    return jsonify(weather_data)



if __name__ == "__main__":
    app.run(debug=True)