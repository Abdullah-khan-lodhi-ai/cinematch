# cinematch.py
# Core recommendation and clustering functions used by the notebooks and app.

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans


def load_data(folder="data/clean"):
    ratings = pd.read_csv(f"{folder}/ratings_clean.csv")
    movies = pd.read_csv(f"{folder}/movies_clean.csv")
    content = pd.read_csv(f"{folder}/movie_content.csv")
    links = pd.read_csv(f"{folder}/links_clean.csv")
    return ratings, movies, content, links


def build_parts(data, items, users, content):
    """Popularity, content, item-item CF and taste groups from one ratings table (Modules 2, 3, 6)."""
    count = data.groupby("movieId").size().reindex(items).fillna(0).values

    # popularity: weighted rating
    st = data.groupby("movieId")["rating"].agg(["mean", "count"])
    C, m = st["mean"].mean(), st["count"].quantile(0.90)
    wr = (st["count"] / (st["count"] + m) * st["mean"] + m / (st["count"] + m) * C)
    wr = wr.reindex(items).fillna(C).values

    # content: TF-IDF item profiles
    text = content.set_index("movieId").reindex(items)["content"].fillna("")
    X = TfidfVectorizer(stop_words="english").fit_transform(text)

    # item-item CF: centered cosine with shrinkage, movies with 10+ ratings
    R = data.pivot_table(index="userId", columns="movieId", values="rating").reindex(index=users, columns=items).values
    keep = np.where(count >= 10)[0]
    Rk = R[:, keep]
    S = cosine_similarity(np.nan_to_num(Rk - np.nanmean(Rk, axis=0)).T)
    rated = (~np.isnan(Rk)).astype(float)
    common = rated.T @ rated
    S = S * common / (common + 20)
    np.fill_diagonal(S, 0)

    return {"count": count, "wr": wr, "X": X, "S": S, "keep": keep,
            "k_pos": {j: p for p, j in enumerate(keep)}}


def train_mf(data, users, items, k=50, epochs=40, lr=0.01, reg=0.1):
    """Matrix factorization with SGD (Module 4)."""
    u_pos = {u: p for p, u in enumerate(users)}
    i_pos = {i: p for p, i in enumerate(items)}
    rng = np.random.default_rng(42)
    P = rng.normal(0, 0.1, (len(users), k))
    Q = rng.normal(0, 0.1, (len(items), k))
    bu, bi = np.zeros(len(users)), np.zeros(len(items))
    mu = data["rating"].mean()
    U, I, Rv = data["userId"].map(u_pos).values, data["movieId"].map(i_pos).values, data["rating"].values
    for epoch in range(epochs):
        for n in rng.permutation(len(Rv)):
            u, i = U[n], I[n]
            err = Rv[n] - (mu + bu[u] + bi[i] + P[u] @ Q[i])
            bu[u] += lr * (err - reg * bu[u])
            bi[i] += lr * (err - reg * bi[i])
            p_old = P[u].copy()
            P[u] += lr * (err * Q[i] - reg * P[u])
            Q[i] += lr * (err * p_old - reg * Q[i])
    return {"mu": mu, "bu": bu, "bi": bi, "P": P, "Q": Q}


def scale(x, mask):
    lo, hi = x[mask].min(), x[mask].max()
    return (x - lo) / (hi - lo + 1e-9)


def hybrid_scores(user_ratings, parts, mf, w, i_pos, u_index=None, min_ratings=10):
    """w = (pop, content, cf, mf). user_ratings = {movieId: rating}. u_index = row of the user in the MF model."""
    n_items = len(parts["count"])
    mask = parts["count"] >= min_ratings
    rated = [i_pos[m] for m in user_ratings if m in i_pos]
    liked = [i_pos[m] for m, r in user_ratings.items() if r >= 4 and m in i_pos] or rated

    pop = scale(parts["wr"], mask)

    profile = np.asarray(parts["X"][liked].mean(axis=0))
    cb = scale(cosine_similarity(profile, parts["X"]).flatten(), mask)

    cf = np.zeros(n_items)
    liked_k = [parts["k_pos"][j] for j in liked if j in parts["k_pos"]]
    if liked_k:
        cf[parts["keep"]] = parts["S"][:, liked_k].clip(0).sum(axis=1)
    cf = scale(cf, mask)

    if u_index is not None:
        mfs = scale(mf["mu"] + mf["bu"][u_index] + mf["bi"] + mf["Q"] @ mf["P"][u_index], mask)
        w_mf = w[3]
    else:
        mfs, w_mf = np.zeros(n_items), 0          # a new user has no MF vector

    score = w[0] * pop + w[1] * cb + w[2] * cf + w_mf * mfs
    score[~mask] = -1
    score[rated] = -1
    return score


def why(movie_pos, liked_pos, parts, titles, items):
    """Reason for a recommendation: the liked movie that is most similar to it."""
    if movie_pos in parts["k_pos"]:
        best, best_sim = None, 0
        for j in liked_pos:
            if j in parts["k_pos"]:
                s = parts["S"][parts["k_pos"][movie_pos], parts["k_pos"][j]]
                if s > best_sim:
                    best, best_sim = j, s
        if best is not None:
            return "because you liked " + titles[items[best]]
    return "popular and highly rated"


# Taste groups (K-Means)

GENRES = ["Action", "Adventure", "Animation", "Children", "Comedy", "Crime", "Documentary", "Drama",
          "Fantasy", "Film-Noir", "Horror", "Musical", "Mystery", "Romance", "Sci-Fi", "Thriller", "War", "Western"]


def genre_profile(data, movies):
    """Share of each genre in every user's ratings."""
    d = data.merge(movies[["movieId", "genres"]], on="movieId")
    d["genre"] = d["genres"].str.split("|")
    d = d.explode("genre").reset_index(drop=True)
    d = d[d["genre"].isin(GENRES)]
    share = d.groupby(["userId", "genre"]).size().unstack(fill_value=0)
    share = share.reindex(columns=GENRES, fill_value=0)
    return share.div(share.sum(axis=1), axis=0)


def fit_groups(data, movies, k=4):
    share = genre_profile(data, movies)
    scaler = StandardScaler().fit(share)
    km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(scaler.transform(share))
    labels = pd.Series(km.labels_, index=share.index)
    diff = share.groupby(km.labels_).mean() - share.mean()
    names = {c: " & ".join(diff.loc[c].sort_values(ascending=False).index[:2]) + " fans" for c in diff.index}
    return {"share": share, "scaler": scaler, "km": km, "labels": labels, "names": names}


def group_of(user_ratings, movies, groups):
    """Put a (new) user in the nearest taste group."""
    df = pd.DataFrame({"userId": 0, "movieId": list(user_ratings), "rating": list(user_ratings.values())})
    share = genre_profile(df, movies)
    return int(groups["km"].predict(groups["scaler"].transform(share))[0])


def group_popular(data, groups, group, items, min_ratings=10):
    """Weighted rating inside one taste group."""
    members = groups["labels"][groups["labels"] == group].index
    d = data[data["userId"].isin(members)]
    st = d.groupby("movieId")["rating"].agg(["mean", "count"])
    C, m = st["mean"].mean(), max(st["count"].quantile(0.90), min_ratings)
    wr = (st["count"] / (st["count"] + m) * st["mean"] + m / (st["count"] + m) * C)
    return wr.reindex(items).fillna(0).values
