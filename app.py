import streamlit as st
import requests
import pandas as pd
import math
import folium
from streamlit_folium import folium_static
from sentence_transformers import SentenceTransformer, util
from streamlit_geolocation import streamlit_geolocation

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(d_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def fetch_osm_places(lat, lon, radius=3000):
    overpass_urls = [
        "https://overpass-api.de/api/interpreter",
        "https://lz4.overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter"
    ]

    query = f"""
    [out:json][timeout:25];
    (
      node["amenity"~"restaurant|cafe|fast_food|bakery"](around:{radius},{lat},{lon});
    );
    out center;
    """

    for url in overpass_urls:
        try:
            response = requests.get(url, params={'data': query}, timeout=25)
            if response.status_code != 200 or not response.text.strip():
                continue

            data = response.json()
            if "elements" not in data or len(data["elements"]) == 0:
                continue

            places = []
            for element in data["elements"]:
                tags = element.get("tags", {})
                name = tags.get("name", "Unknown")
                amenity = tags.get("amenity", "Unknown")
                cuisine = tags.get("cuisine", "Unknown")
                address = tags.get("addr:street", "") or tags.get("addr:city", "") or "No address info"
                places.append({
                    "name": name,
                    "type": amenity,
                    "cuisine_keywords": cuisine,
                    "latitude": element.get("lat"),
                    "longitude": element.get("lon"),
                    "address": address
                })
            return pd.DataFrame(places)
        except Exception:
            continue

    st.error("All Overpass servers failed or returned no data. Try again later.")
    return pd.DataFrame()


def enrich_keywords(df):
    enriched = []
    for _, row in df.iterrows():
        base = str(row['cuisine_keywords']).lower().strip()
        t = row['type']

        if "indian" in base:
            base += " spicy curry masala biryani"
        elif "chinese" in base:
            base += " noodles fried rice spicy sauce"
        elif "italian" in base:
            base += " pizza pasta cheesy garlic"
        elif "bakery" in t:
            base += " sweet cake bread pastry"
        elif "cafe" in t:
            base += " coffee dessert snack sweet"
        elif "fast_food" in t:
            base += " burger fries sandwich quick"
        elif base == "" or base == "nan":
            base = "food meal eat tasty snacks"
        enriched.append(base)

    df["cuisine_keywords"] = enriched
    return df


model = SentenceTransformer('all-MiniLM-L6-v2')


def get_recommendations(df, craving, user_lat, user_lon):
    if df.empty:
        return pd.DataFrame()

    craving_emb = model.encode(craving, convert_to_tensor=True)
    cuisine_embs = model.encode(df['cuisine_keywords'].fillna(""), convert_to_tensor=True)

    similarities = util.cos_sim(craving_emb, cuisine_embs).cpu().numpy().flatten()

    df['distance_km'] = df.apply(
        lambda r: haversine_distance(user_lat, user_lon, r['latitude'], r['longitude']), axis=1)
    df['similarity'] = similarities
    df['score'] = (0.7 * df['similarity']) + (0.3 * (1 / (1 + df['distance_km'])))

    filtered = df[df['similarity'] > 0.2]
    return filtered.sort_values(by='score', ascending=False).head(10)


#Streamlit
st.set_page_config(page_title="Smart Craving Finder", page_icon="🍽️", layout="wide")
st.title("🍽️ Smart Craving Finder")
st.write("Discover nearby cafés and restaurants that match your cravings — now with real GPS detection and semantic understanding!")

# GPS
st.subheader("📍 Location Detection (Real GPS + Manual Fallback)")
st.info("Click **Allow** when your browser asks for location permission to use real GPS coordinates.")

location = streamlit_geolocation()

if location and location["latitude"] and location["longitude"]:
    user_lat = location["latitude"]
    user_lon = location["longitude"]
    st.success(f"✅ Real GPS detected: Latitude = {user_lat}, Longitude = {user_lon}")
else:
    st.warning("⚠️ Waiting for GPS permission or no GPS detected yet.")

st.caption("If detection doesn’t work, enter your location manually:")
col1, col2 = st.columns(2)
manual_lat = col1.number_input("Manual Latitude", value=12.9716)
manual_lon = col2.number_input("Manual Longitude", value=77.5946)

user_lat = user_lat if location and location["latitude"] else manual_lat
user_lon = user_lon if location and location["longitude"] else manual_lon

radius = st.slider("Search radius (in meters)", 1000, 5000, 3000)

# Craving input
craving = st.text_input("What are you craving today?", placeholder="e.g., something spicy or sweet dessert")

# Search button
if st.button("Find Nearby Places"):
    with st.spinner("Fetching nearby places and understanding your craving..."):
        df = fetch_osm_places(user_lat, user_lon, radius)
        df = enrich_keywords(df)

        if df.empty:
            st.warning("No nearby restaurants or cafés found. Try increasing the radius or check your location.")
        else:
            results = get_recommendations(df, craving, user_lat, user_lon)
            if results.empty:
                st.info("No strong matches for your craving. Try describing it differently!")
            else:
                st.success("Here are your best matches near you:")
                for _, row in results.iterrows():
                    st.markdown(f"""
                    ### 🍴 {row['name']} ({row['type'].title()})
                    **Distance:** 📍 {row['distance_km']:.2f} km  
                    **Address:** {row['address']}  
                    """)

                # Map view
                st.subheader("🗺️ Map View")
                m = folium.Map(location=[user_lat, user_lon], zoom_start=14)
                folium.Marker(
                    [user_lat, user_lon],
                    tooltip="You are here",
                    icon=folium.Icon(color="red", icon="user")
                ).add_to(m)

                for _, row in results.iterrows():
                    folium.Marker(
                        [row['latitude'], row['longitude']],
                        tooltip=f"{row['name']} ({row['type']})",
                        popup=row['address']
                    ).add_to(m)
                folium_static(m)
