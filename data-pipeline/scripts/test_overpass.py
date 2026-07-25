# import requests

# query = """
# node["amenity"="cafe"](-33.8930,151.2070,-33.8800,151.2160);
# out;
# """

# response = requests.post(
#     "https://overpass-api.de/api/interpreter",
#     data={"data": query}
# )

# print("Status code:", response.status_code)
# print(response.text[:500])


# import requests

# query = """
# node["amenity"="cafe"](-33.8930,151.2070,-33.8800,151.2160);
# out;
# """

# response = requests.post(
#     "https://overpass.kumi.systems/api/interpreter",
#     data={"data": query}
# )

# print("Status code:", response.status_code)
# print(response.text[:500])


import requests

query = """
[out:json];
node["amenity"="cafe"](-33.8930,151.2070,-33.8800,151.2160);
out;
"""

headers = {
    "User-Agent": "CitySoulScore/0.1 (learning project)"
}

response = requests.post(
    "https://overpass-api.de/api/interpreter",
    data={"data": query},
    headers=headers
)

print("Status code:", response.status_code)
print(response.text[:500])