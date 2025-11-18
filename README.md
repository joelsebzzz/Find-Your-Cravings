# Find-Your-Cravings
A Smart Craving-Based Restaurant Recommendation System Using Streamlit &amp; Semantic Search
FindYourCravings helps users discover nearby restaurants, cafés, and food spots based on what they feel like eating.
Instead of searching by category, this app understands natural language cravings like:
“something spicy”
“sweet dessert”
“cheesy Italian food”
“light snacks”
“cold drinks”
Using semantic embeddings, live OSM data, and GPS, it delivers accurate and intelligent food recommendations near the user.

> Features
-Craving-Based Recommendations
 Understands user cravings using Sentence Transformers (MiniLM) and matches them with cuisine keywords.

-Real-Time Location Detection
 Automatically fetches your GPS location using browser geolocation, with manual input fallback.

-Nearby Places from OpenStreetMap
 Fetches restaurants, cafés, bakeries, and fast-food places using the Overpass API.

-Distance-Aware Ranking
 Combines semantic similarity + real distance using the Haversine formula.

-Interactive Map View
 Plots your location and top recommendations on a Folium map embedded inside Streamlit.

-Fallback-Resilient API Requests
 Uses multiple Overpass servers to ensure availability.

> Tech Stack
-Component	Technology
-Frontend/UI	Streamlit
-NLP Model	Sentence Transformer (all-MiniLM-L6-v2)
-Map Rendering	Folium + streamlit-folium
-Geolocation	streamlit-geolocation
-Data Fetching	OpenStreetMap Overpass API
-Data Processing	Pandas
-Distance calculation	Haversine Formula

> Architecture Overview
1.User opens the app
2.GPS location fetched via browser → fallback to manual input
3.OSM Overpass API fetches restaurants/cafés within radius
4.Cuisine keywords are enriched for better semantic understanding
5.User craving is converted into an embedding vector

-System computes:
 Similarity score
 Distance score
 Results are ranked using:
 Final Score = 0.7 × similarity  +  0.3 × (1 / (1 + distance))
 Results and map are displayed

> Installation
-Clone the repository:
git clone https://github.com/yourusername/FindYourCravings.git
cd FindYourCravings

-Install dependencies
pip install -r requirements.txt

-Run the App
streamlit run app.py

-Project Structure
FindYourCravings/
│── app.py                   # Main Streamlit application
│── requirements.txt         # Project dependencies
└── README.md                # Documentation

> Core Functions Summary
-haversine_distance()
 Calculates distance between two coordinates.

-fetch_osm_places()
 Fetches nearby food places with multiple Overpass API fallbacks.

-enrich_keywords()
 Expands cuisine tags into semantically richer descriptions.

-get_recommendations()
 Computes embeddings → similarity → ranking → returns top places.

> Future Enhancements
-User preference learning (history-based recommendations)
-Vegetarian / budget / trending filters
-Google Places API integration
-Restaurant photos & menus
-Saved favorites
-Cloud deployment (Streamlit Community Cloud / Render)

> Contributing
Feel free to fork the repo, open issues, or submit pull requests.


> Acknowledgements
-OpenStreetMap Contributors
-Overpass API
-SentenceTransformers Team
-Streamlit Community
