# CineMatch - Movie Recommendation System

This is our Data Mining (Theory and Lab) semester project at the Institute of Space Technology, Islamabad (BS-AI-01).

Group Members:
- Umer Javaid (240901031)
- Abdullah Khan Lodhi (240901037)
- Saman Zafar (240901050)
- Sobia Shaheen (240901011)

Supervisors:
- Ms. Rana Khattak (Theory)
- Sir Saad (Lab)

## About the Project

CineMatch is a hybrid movie recommendation system built on the MovieLens ml-latest-small dataset (610 users, 9,737 movies after cleaning, and 100,832 ratings). It combines four methods into one hybrid score:

1. Popularity model using the IMDb weighted rating formula
2. Content-based filtering using TF-IDF on movie genres and tags with cosine similarity
3. Item-item collaborative filtering using centered cosine similarity, shrinkage, and global baseline
4. Matrix factorization trained with Stochastic Gradient Descent (SGD)

The project also includes Apriori association rules ("people who liked X also liked Y"), K-Means clustering to group users into 4 taste groups, cold-start recommendations for new users, and an evaluation comparing all methods using RMSE, MAE, Precision@10, Recall@10, coverage, and diversity.

## Main Results

- Best rating prediction (RMSE): Matrix factorization with 0.8442 (Item-item CF + baseline: 0.8616)
- Best Top-10 ranking (Precision@10): Hybrid model with 0.184 (Item-item CF: 0.166, Popularity: 0.118)
- Hybrid Recall@10: 0.164
- Catalog coverage: 12.0% for Hybrid compared to 2.0% for Popularity

## Project Files

- 01_data_cleaning_eda.ipynb: data inspection, cleaning, and exploratory plots
- 02_popularity_content.ipynb: weighted rating and TF-IDF content-based recommender
- 03_collaborative_filtering.ipynb: global baseline, user-user CF, and item-item CF
- 04_matrix_factorization.ipynb: matrix factorization with SGD and saved model
- 05_hybrid_engine.ipynb: hybrid weight tuning, cold start, and Apriori rules
- 06_clustering_evaluation.ipynb: K-Means user groups and final evaluation
- cinematch.py: shared recommendation and clustering functions
- app.py: Streamlit web application
- ui.py: styling and layout helpers for the web app
- data/: raw MovieLens CSV files and cleaned files in data/clean/
- models/: saved MF model (mf_model.npz), hybrid weights, and evaluation metrics
- static/: local fonts and banner image
- requirements.txt: required Python libraries
- run_app.bat: shortcut to launch the app on Windows

## How to Run Locally

1. Extract the zip file and open a terminal (CMD or Anaconda Prompt) inside the CineMatch folder.
2. Install the required packages:
   pip install -r requirements.txt
3. Start the Streamlit app:
   python -m streamlit run app.py
4. Open http://localhost:8501 in your browser. On Windows you can also double-click run_app.bat.

Note: Python 3.10 to 3.13 is supported. The first startup takes around 10-20 seconds while the data and model load.

## Dataset Reference

MovieLens ml-latest-small dataset from GroupLens Research, University of Minnesota (https://grouplens.org/datasets/movielens/).
F. Maxwell Harper and Joseph A. Konstan. 2015. The MovieLens Datasets: History and Context. ACM Transactions on Interactive Intelligent Systems (TiiS) 5, 4: 19:1-19:19.
