# CineMatch Project Guide

This file is a quick guide to how the CineMatch project is organized and how to run it.

## 1. Overview

CineMatch recommends movies to users based on the MovieLens ml-latest-small dataset (610 users, 9,737 movies, 100,832 ratings after cleaning).

The hybrid model gives each candidate movie a score using four parts:
- Popularity (weight 0.2): weighted rating based on average score and number of ratings
- Content-based (weight 0.1): TF-IDF vectors built from genres and tags using cosine similarity
- Collaborative filtering (weight 0.5): item-item centered cosine similarity with shrinkage and global baseline
- Matrix factorization (weight 0.2): latent factor model trained with SGD (50 factors, 40 epochs)

For a brand-new user with no ratings, the app shows the top weighted-rating movies. Once the user rates a few movies, recommendations are computed immediately using popularity, content-based filtering, and item-item CF without retraining.

## 2. Notebook Order

If you want to run the full pipeline from scratch, open Jupyter Notebook or VS Code and run the notebooks in order:
1. 01_data_cleaning_eda.ipynb - checks missing values, merges 5 duplicate movies, cleans tags, computes sparsity (98.3%), and saves cleaned CSVs in data/clean/.
2. 02_popularity_content.ipynb - computes weighted ratings and builds TF-IDF movie profiles.
3. 03_collaborative_filtering.ipynb - splits data 80/20 per user, computes global baseline, user-user CF, and item-item CF, and checks RMSE.
4. 04_matrix_factorization.ipynb - trains SGD matrix factorization and saves models/mf_model.npz (takes around 2-3 minutes).
5. 05_hybrid_engine.ipynb - tunes hybrid weights on even-ID users, evaluates on odd-ID users, tests cold start, and mines Apriori rules.
6. 06_clustering_evaluation.ipynb - runs K-Means (k = 4) to form user taste groups and runs the final top-10 comparison.

## 3. Web Application Pages

The Streamlit app (app.py) has 8 pages:
- Home: project overview, dataset numbers, trending movies, and genre share
- Explore Data: dataset charts, sparsity explanation, and cleaning summary
- Top Movies: weighted rating leaderboard with search, genre filter, and sorting
- Similar Movies: compare content-based, item-item CF, and Apriori "also liked" results for any movie
- For You: pick an existing user to see their profile, past favourites, and top 10 hybrid recommendations with reasons
- New User: select and rate movies to get instant cold-start recommendations and taste group assignment
- Taste Groups: K-Means user clusters (k = 4), PCA scatter plot, genre breakdown, and top movies per group
- Evaluation: RMSE, MAE, Precision@10, Recall@10, coverage, diversity, and neighbour-count results

## 4. Running the App

Make sure you are inside the CineMatch folder (where app.py is located), then run:

    pip install -r requirements.txt
    python -m streamlit run app.py

Then open http://localhost:8501 in your browser.
