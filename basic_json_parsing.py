import json
import requests

url = "https://abhi-api.vercel.app/api/game/dare"
try:
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        print(data, "Success")
    else:
        print(f"Failed to fetch data: {response.status_code}")
except requests.RequestException as e:
    print("An error occurred:", e)


# with open("sample_json.json", "r") as f:
#     data = json.load(f)
# print(data)