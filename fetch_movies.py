import requests
import pandas as pd
import time
import os

API_KEY = " "
BASE_URL = "https://api.themoviedb.org/3"
CSV_FILE = "movies.csv"

def get_keywords(movie_id):
    url = f"{BASE_URL}/movie/{movie_id}/keywords"
    res = requests.get(url, params={"api_key": API_KEY}).json()
    return ", ".join([k["name"] for k in res.get("keywords", [])])

# -------------------------------
# Categorizing movies
# -------------------------------

def get_movies(page=1, genre_id=28, start_date="2020-01-01", end_date="2025-12-31"):
    url = f"{BASE_URL}/discover/movie"

    params = {
        "api_key": API_KEY,
        "language": "en-US",
        "region": "IN",
        "with_original_language": "en",
        "sort_by": "popularity.desc",
        "page": page
    }

    if genre_id:
        params["with_genres"] = genre_id

    if start_date:
        params["primary_release_date.gte"] = start_date

    if end_date:
        params["primary_release_date.lte"] = end_date

    response = requests.get(url, params=params)
    return response.json().get("results", [])


# -------------------------------
# Load existing CSV if present
# -------------------------------
if os.path.exists(CSV_FILE):
    existing_df = pd.read_csv(CSV_FILE)
else:
    existing_df = pd.DataFrame(columns=["title", "content"])

new_movies = []


TOTAL_PAGES = 3   # number of pages to fetch

for page in range(1, TOTAL_PAGES + 1):
    movies = get_movies(page=page)

    if not movies:
        break

    for m in movies:
        keywords = get_keywords(m["id"])
        combined_text = f"{m['overview']} {keywords}"

        title_en = m.get("title")
        original_title = m.get("original_title")

        if not title_en or not title_en.isascii():
            title_en = original_title

        new_movies.append({
            "title": title_en,
            "content": combined_text
        })

        time.sleep(0.2)


new_df = pd.DataFrame(new_movies)

# -------------------------------
# Merge + remove duplicates
# -------------------------------
final_df = pd.concat([existing_df, new_df], ignore_index=True)
final_df.drop_duplicates(subset="title", inplace=True)

# -------------------------------
# Save back to CSV
# -------------------------------
final_df.to_csv(CSV_FILE, index=False, encoding="utf-8-sig")

print(f"movies.csv updated successfully. Total movies: {len(final_df)}")

