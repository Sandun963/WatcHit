from flask import Flask, render_template, request
from sentence_transformers import SentenceTransformer, util
import pandas as pd
import os

app = Flask(__name__)

# Load TMDB-generated dataset
movies = pd.read_csv("movies.csv", encoding="utf-8-sig")
movies["content"] = movies["content"].fillna("")

# Load model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Precompute embeddings
embeddings = model.encode(movies["content"].tolist(), convert_to_tensor=True)

@app.route("/", methods=["GET", "POST"])
def index():
    recommendations = []
    user_input = None

    if request.method == "POST":
        user_input = request.form["keywords"].strip()

        user_embedding = model.encode(user_input, convert_to_tensor=True)
        scores = util.cos_sim(user_embedding, embeddings)[0]

        top_indices = scores.argsort(descending=True)[:5]
        recommendations = movies.iloc[top_indices.cpu().numpy()]["title"].tolist()

    return render_template(
        "index.html",
        recommendations=recommendations,
        selected_keywords=user_input
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
