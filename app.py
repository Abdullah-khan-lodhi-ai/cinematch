# CineMatch Streamlit web application
# Run with: python -m streamlit run app.py

import json
import numpy as np
import pandas as pd
import altair as alt
import streamlit as st
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import cosine_similarity

import cinematch as cm
import ui

st.set_page_config(page_title="CineMatch - Movie Recommender", layout="wide",
                   initial_sidebar_state="expanded")


# Data and models (loaded once and cached)
@st.cache_resource(show_spinner="Loading CineMatch data and models...")
def load_all():
    ratings, movies, content, links = cm.load_data()
    users = sorted(ratings["userId"].unique())
    items = sorted(ratings["movieId"].unique())
    i_pos = {i: p for p, i in enumerate(items)}
    u_pos = {u: p for p, u in enumerate(users)}

    parts = cm.build_parts(ratings, items, users, content)
    f = np.load("models/mf_model.npz")
    mf = {k: f[k] for k in ["mu", "bu", "bi", "P", "Q"]}
    weights = tuple(json.load(open("models/hybrid_weights.json"))["weights"])
    rules = pd.read_csv("data/clean/also_liked_rules.csv")
    groups = cm.fit_groups(ratings, movies, k=4)
    pca_xy = PCA(n_components=2, random_state=42).fit_transform(groups["scaler"].transform(groups["share"]))
    results = json.load(open("models/evaluation_results.json"))

    info = movies.set_index("movieId")
    info["tmdbId"] = links.set_index("movieId")["tmdbId"]
    info = info.reindex(items)
    info["count"] = parts["count"]
    info["WR"] = parts["wr"]
    info["mean"] = ratings.groupby("movieId")["rating"].mean().reindex(items).values
    return dict(ratings=ratings, movies=movies, info=info, items=items, i_pos=i_pos, u_pos=u_pos, parts=parts,
                mf=mf, weights=weights, rules=rules, groups=groups, pca_xy=pca_xy, results=results)


D = load_all()
ratings, movies, info, items = D["ratings"], D["movies"], D["info"], D["items"]
i_pos, u_pos, parts, mf, weights = D["i_pos"], D["u_pos"], D["parts"], D["mf"], D["weights"]
rules, groups, results = D["rules"], D["groups"], D["results"]
titles = info["title"]
known = info[info["count"] >= 10]                 # movies with enough ratings to recommend


# Light / dark mode
if "mode" not in st.session_state:
    st.session_state.mode = "dark" if st.query_params.get("mode") == "dark" else "light"
T = ui.MODES[st.session_state.mode]
st.markdown(ui.css(T), unsafe_allow_html=True)


def md(html):
    st.markdown(html, unsafe_allow_html=True)


def chart(c, height=280):
    """Common chart style for Altair plots."""
    return (c.properties(height=height, background=T["card"], padding={"left": 4, "right": 12, "top": 8, "bottom": 4})
            .configure_axis(labelColor=T["muted"], titleColor=T["muted"], gridColor=T["border"], domainColor=T["border"],
                            tickColor=T["border"], labelFont=ui.FONT, titleFont=ui.FONT, labelFontSize=12.5, titleFontSize=12.5,
                            titleFontWeight=600, labelLimit=220, labelPadding=6, titlePadding=10)
            .configure_view(strokeWidth=0)
            .configure_legend(labelColor=T["text"], titleColor=T["muted"], labelFont=ui.FONT, titleFont=ui.FONT,
                              labelFontSize=12.5, labelLimit=220, symbolType="circle", orient="bottom", direction="horizontal", columns=2))


def year_of(m):
    y = info.loc[m, "year"]
    return "" if pd.isna(y) else int(y)


def card_link(m):
    return f"?movie={m}&mode={st.session_state.mode}"           # "Similar →" on a card opens Similar Movies for it


def cards(movie_ids, reasons=None, rating=True, ranks=False):
    html = []
    for n, m in enumerate(movie_ids):
        badge = f"{info.loc[m, 'mean']:.1f}" if rating else ""
        html.append(ui.movie_card(info.loc[m, "title"], year_of(m), info.loc[m, "genres"], badge,
                                  reasons[n] if reasons else "", card_link(m), rank=n + 1 if ranks else None))
    return f'<div class="grid">{"".join(html)}</div>'


def show_grid(movie_ids, reasons=None, rating=True, ranks=False):
    md(cards(movie_ids, reasons, rating, ranks))


def hybrid_top(user_ratings, user=None, n=10):
    u_index = u_pos[user] if user is not None else None
    s = cm.hybrid_scores(user_ratings, parts, mf, weights, i_pos, u_index=u_index)
    liked = [i_pos[m] for m, r in user_ratings.items() if r >= 4]
    top = np.argsort(-s)[:n]
    return [items[j] for j in top], [cm.why(j, liked, parts, titles, items) for j in top]


# Pages
def home():
    last = ratings["timestamp"].max() - 2 * 365 * 24 * 3600
    trend = ratings[ratings["timestamp"] >= last].groupby("movieId").size().sort_values(ascending=False)
    md(ui.hero() + ui.stats([
        ("film", f"{len(movies):,}", "Movies"),
        ("users", f"{ratings['userId'].nunique():,}", "Users"),
        ("star", f"{ratings['rating'].mean():.2f}", "Avg rating (out of 5)"),
        ("chart", f"{len(ratings):,}", "Ratings"),
    ], float_=True))

    # trending carousel: 5 at a time from the 15 most rated movies of the last two years
    n_pages = 3
    page = st.session_state.get("tr_page", 0)
    with st.container(key="trhead"):
        c1, c2, c3, c4 = st.columns([6, 1, 0.38, 0.38], vertical_alignment="center")
        c1.markdown(ui.trending_head(), unsafe_allow_html=True)
        c2.markdown(f'<div style="text-align:right"><a class="lnk" href="top-movies" target="_self">'
                    f'See All {ui.icon("arrow", 16)}</a></div>', unsafe_allow_html=True)
        with c3:
            if st.button("‹", key="prev", disabled=page == 0, help="Previous"):
                st.session_state.tr_page = page - 1
                st.rerun()
        with c4:
            if st.button("›", key="next", disabled=page == n_pages - 1, help="Next"):
                st.session_state.tr_page = page + 1
                st.rerun()
    show_grid(list(trend.index[page * 5:page * 5 + 5]))

    g = movies["genres"].str.split("|").explode()
    g = g[g != "Unknown"].value_counts()
    top = pd.concat([g.head(6), pd.Series({"Others": g.iloc[6:].sum()})])
    pct = (top / top.sum() * 100).round(0).astype(int)
    md(ui.three_sections(list(top.values), list(top.index), list(pct.values), T["chart"][:6] + ["#CBD5E1"], len(movies),
                         f"A hybrid movie recommendation system that mixes popularity, content-based filtering, collaborative "
                         f"filtering and matrix factorization, built on {len(ratings):,} real MovieLens ratings."))


def explore():
    md(ui.page_header("chart", "Know your data", "Explore Data", "MovieLens ml-latest-small after cleaning."))
    per_user = ratings.groupby("userId").size()
    per_movie = ratings.groupby("movieId").size()
    n_u, n_m = ratings["userId"].nunique(), ratings["movieId"].nunique()
    density = len(ratings) / (n_u * n_m)
    md(ui.stats([
        ("grid", f"{(1 - density) * 100:.1f}%", "Sparsity", f"{len(ratings):,} of {n_u * n_m:,} user-movie cells filled"),
        ("users", f"{per_user.median():.0f}", "Median ratings / user", f"min {per_user.min()} · max {per_user.max():,}"),
        ("film", f"{(per_movie == 1).sum():,}", "Movies with 1 rating", "the long tail"),
        ("calendar", "1996-2018", "Rating period", "22 years of activity"),
    ]))
    with st.expander("How sparsity is calculated"):
        md(ui.formula(f"Sparsity = 1 − ratings ÷ (users × movies) = 1 − {len(ratings):,} ÷ ({n_u} × {n_m:,}) = "
                      f"<code>{(1 - density) * 100:.1f}%</code>. Most user-movie pairs have no rating, which is why "
                      f"collaborative filtering needs shrinkage and a baseline."))

    c1, c2 = st.columns(2, gap="medium")
    with c1, st.container(key="card_rd"):
        md(ui.section("Rating distribution", "how often each star value was given", small=True))
        rd = ratings["rating"].value_counts().sort_index().reset_index()
        rd.columns = ["rating", "count"]
        st.altair_chart(chart(alt.Chart(rd).mark_bar(color=T["primary"], cornerRadiusEnd=4).encode(
            x=alt.X("rating:O", title="stars", axis=alt.Axis(labelAngle=0)), y=alt.Y("count:Q", title="ratings"),
            tooltip=["rating", "count"])), width="stretch")
    with c2, st.container(key="card_genre"):
        md(ui.section("Movies per genre", "a movie can have several genres", small=True))
        g = movies["genres"].str.split("|").explode().value_counts().reset_index()
        g.columns = ["genre", "movies"]
        st.altair_chart(chart(alt.Chart(g).mark_bar(color=T["primary2"], cornerRadiusEnd=4).encode(
            x=alt.X("movies:Q"), y=alt.Y("genre:N", sort="-x", title=None), tooltip=["genre", "movies"])), width="stretch")
    c3, c4 = st.columns(2, gap="medium")
    with c3, st.container(key="card_tail"):
        md(ui.section("Ratings per movie", "sorted, log scale: the long tail", small=True))
        pm = pd.DataFrame({"rank": range(1, len(per_movie) + 1), "ratings": per_movie.sort_values(ascending=False).values})
        st.altair_chart(chart(alt.Chart(pm).mark_line(color=T["primary"], strokeWidth=2.5).encode(
            x=alt.X("rank:Q", title="movies, most to least rated"), y=alt.Y("ratings:Q", scale=alt.Scale(type="log")))),
            width="stretch")
    with c4, st.container(key="card_year"):
        md(ui.section("Movies by release year", "from 1930", small=True))
        yc = movies["year"].dropna().astype(int).value_counts().sort_index().reset_index()
        yc.columns = ["year", "movies"]
        yc = yc[yc["year"] >= 1930]
        st.altair_chart(chart(alt.Chart(yc).mark_line(color=T["primary"], strokeWidth=2.5).encode(
            x=alt.X("year:Q", axis=alt.Axis(format="d")), y="movies:Q", tooltip=["year", "movies"])), width="stretch")
    c5, c6 = st.columns(2, gap="medium")
    with c5, st.container(key="card_users"):
        md(ui.section("User activity", "how many movies each user rated", small=True))
        pu = pd.DataFrame({"ratings": per_user.values})
        st.altair_chart(chart(alt.Chart(pu).mark_bar(color=T["primary2"]).encode(
            x=alt.X("ratings:Q", bin=alt.Bin(maxbins=40), title="ratings given"), y=alt.Y("count()", title="users"))),
            width="stretch")
    with c6, st.container(key="card_ryear"):
        md(ui.section("Ratings given per year", "when the ratings were made", small=True))
        ry = pd.to_datetime(ratings["timestamp"], unit="s").dt.year.value_counts().sort_index().reset_index()
        ry.columns = ["year", "ratings"]
        st.altair_chart(chart(alt.Chart(ry).mark_bar(color=T["chart"][3], cornerRadiusEnd=3).encode(
            x=alt.X("year:O"), y="ratings:Q", tooltip=["year", "ratings"])), width="stretch")

    with st.container(key="card_summary"):
        md(ui.section("Dataset summary", "rows kept after cleaning and what was cleaned", small=True))
        md(ui.table(pd.DataFrame({
            "File": ["ratings", "movies", "tags", "links"],
            "Rows after cleaning": [f"{len(ratings):,}", f"{len(movies):,}", "3,552", "9,737"],
            "Cleaning done": ["5 duplicate movies merged; ratings averaged and rounded to 0.5",
                              "year split from title; 34 missing genres set to Unknown",
                              "lowercased; 131 'in netflix queue' tags removed", "8 movies without tmdbId (no poster)"]}),
            num_cols=("Rows after cleaning",)))


def top_movies():
    md(ui.page_header("trophy", "Popularity model", "Top Movies", "Best movies by weighted rating, with search and filters."))
    md(ui.formula("Weighted rating <code>WR = v/(v+m)·R + m/(v+m)·C</code>, so a movie with one 5-star rating cannot reach the top."))
    with st.container(key="card_filters"):
        c1, c2, c3, c4 = st.columns([2, 1.4, 1.2, 0.8], gap="medium")
        q = c1.text_input("Search title", placeholder="e.g. star wars", key="tm_search")
        genre = c2.selectbox("Genre", ["All genres"] + cm.GENRES, key="tm_genre")
        sort = c3.selectbox("Sort by", ["Weighted rating", "Most rated", "Average rating", "Newest"], key="tm_sort")
        n = c4.selectbox("Show", [10, 20, 40], key="tm_n")
    df = known.copy()
    if q:
        df = df[df["title"].str.contains(q, case=False, regex=False)]
    if genre != "All genres":
        df = df[df["genres"].str.split("|").apply(lambda g: genre in g)]
    col = {"Weighted rating": "WR", "Most rated": "count", "Average rating": "mean", "Newest": "year"}[sort]
    df = df.sort_values(col, ascending=False).head(n)
    if df.empty:
        md(ui.note("No movie matches this search. Try another title or genre."))
        return
    md(ui.section(f"{len(df)} movies", "only movies with at least 10 ratings are listed", "film"))
    show_grid(list(df.index), [f"WR {w:.2f} · {int(c)} ratings" for w, c in zip(df["WR"], df["count"])], ranks=True)


def similar():
    md(ui.page_header("film", "Content · Collaborative · Apriori", "Similar Movies",
                      "Pick a movie and compare three different ways of finding similar ones."))
    options = list(known.sort_values("count", ascending=False)["title"])
    if st.session_state.get("goto_movie") in options:
        st.session_state.sim_movie = st.session_state.pop("goto_movie")
    with st.container(key="card_pick"):
        title = st.selectbox("Search a movie", options, key="sim_movie")
    m = known.index[known["title"] == title][0]
    j = i_pos[m]
    r = info.loc[m]
    md(ui.featured(r["title"], year_of(m), r["genres"], [("star", f"{r['mean']:.2f} average"),
                                                         ("users", f"{int(r['count'])} ratings"), ("trophy", f"WR {r['WR']:.2f}")]))
    t1, t2, t3 = st.tabs(["Content-based (TF-IDF + cosine)", "Collaborative filtering (item-item)", "People also liked (Apriori)"])
    with t1:
        s = cosine_similarity(parts["X"][j], parts["X"]).flatten()
        s[j] = -1
        s[parts["count"] < 10] = -1
        top = np.argsort(-s)[:10]
        md(ui.note("Movies with the most similar genres and tags (TF-IDF item profiles + cosine similarity)."))
        show_grid([items[k] for k in top], [f"cosine similarity {s[k]:.2f}" for k in top])
    with t2:
        if j in parts["k_pos"]:
            s = parts["S"][parts["k_pos"][j]]
            top = np.argsort(-s)[:10]
            md(ui.note("Movies rated in a similar way by the same users (centered cosine with shrinkage)."))
            show_grid([items[parts["keep"][k]] for k in top], [f"similarity {s[k]:.3f}" for k in top])
        else:
            md(ui.note("This movie has fewer than 10 ratings, so collaborative filtering cannot use it."))
    with t3:
        rr = rules[rules["antecedent"] == m].sort_values("lift", ascending=False).head(10)
        if len(rr):
            md(ui.note("Apriori rules on users' liked movies (min support 0.10, min confidence 0.5)."))
            show_grid(list(rr["consequent"]),
                      [f"conf {c:.2f} · lift {l:.2f}" for c, l in zip(rr["confidence"], rr["lift"])])
        else:
            md(ui.note("No strong rule for this movie. Apriori rules exist only for movies liked by at least "
                       "10% of users. Try The Matrix, Kill Bill: Vol. 1 or The Godfather."))


def for_you():
    md(ui.page_header("heart", "Hybrid recommender", "For You",
                      "Choose an existing user to see their profile and their top 10 hybrid recommendations."))
    with st.container(key="card_user"):
        c1, _ = st.columns([1, 3])
        user = c1.selectbox("User ID", sorted(u_pos), key="fy_user")
    ur = ratings[ratings["userId"] == user]
    user_ratings = dict(zip(ur["movieId"], ur["rating"]))
    g = groups["labels"][user]
    fav = ur.merge(movies[["movieId", "genres"]], on="movieId")["genres"].str.split("|").explode().value_counts().index[0]
    md(ui.stats([
        ("film", f"{len(ur)}", "Movies rated", f"{(ur['rating'] >= 4).sum()} rated 4★ or more"),
        ("star", f"{ur['rating'].mean():.2f} ★", "Average rating", f"overall mean is {ratings['rating'].mean():.2f}"),
        ("users", groups["names"][g], "Taste group", "K-Means, k = 4"),
        ("heart", fav, "Favourite genre", "most rated genre"),
    ]))
    md(ui.section("Previously liked", "this user's highest ratings", "heart"))
    best = ur.sort_values(["rating", "timestamp"], ascending=False).head(5)
    show_grid(list(best["movieId"]), [f"user rated {r:.1f} ★" for r in best["rating"]], rating=False)
    md(ui.section("Top 10 hybrid recommendations", f"weights: popularity {weights[0]} · content {weights[1]} · "
                  f"CF {weights[2]} · MF {weights[3]}", "sparkles"))
    ids, reasons = hybrid_top(user_ratings, user=user)
    show_grid(ids, reasons)
    with st.expander("How the hybrid score is calculated"):
        md(ui.formula(f"score = {weights[0]}·Popularity + {weights[1]}·Content + {weights[2]}·CF + {weights[3]}·MF, with each part "
                      f"min-max scaled to 0-1. Movies the user already rated are not recommended again."))


def new_user():
    md(ui.page_header("userplus", "Cold start", "New User",
                      "Tell us a few movies you have watched. Recommendations are made from your ratings straight away."))
    options = list(known.sort_values("count", ascending=False)["title"].head(600))
    with st.container(key="card_pickmovies"):
        md(ui.section("1. Select movies you have watched", "up to 10 · type to search", small=True))
        picked = st.multiselect("Movies", options, max_selections=10, placeholder="Type to search, e.g. Toy Story",
                                key="nu_picked", label_visibility="collapsed")
    rated = {}
    with st.form("new_user_form", border=False):
        md(ui.section("2. Rate them", "0.5 to 5 stars", small=True))
        if picked:
            cols = st.columns(min(len(picked), 3), gap="large")
            for n, t in enumerate(picked):
                mid = known.index[known["title"] == t][0]
                with cols[n % len(cols)]:
                    md(ui.mini(t, year_of(mid)))
                    rated[mid] = st.slider(t, 0.5, 5.0, 4.0, 0.5, key=f"nu_{mid}", label_visibility="collapsed")
        else:
            st.caption("Select at least one movie above, then rate it here.")
        go = st.form_submit_button("Get my recommendations", disabled=not picked)
    if go:
        st.session_state.nu_ratings = rated
    user_ratings = st.session_state.get("nu_ratings", {})
    if not user_ratings:
        md(ui.section("While you decide: most popular movies", "a user with no ratings gets the weighted-rating list", "trophy"))
        top = known.sort_values("WR", ascending=False).head(10)
        show_grid(list(top.index), ["popular and highly rated"] * 10)
        return
    g = cm.group_of(user_ratings, movies, groups)
    liked = sum(r >= 4 for r in user_ratings.values())
    md(ui.stats([
        ("film", str(len(user_ratings)), "Movies you rated", f"{liked} liked (4★ or more)"),
        ("users", groups["names"][g], "Your taste group", "nearest K-Means centroid"),
        ("layers", "Hybrid", "Method", "content + item-item CF + popularity"),
        ("check", "None", "Training needed", "new ratings are used directly"),
    ]))
    if liked == 0:
        md(ui.note("You did not rate any movie 4★ or more, so all your rated movies are used as your profile."))
    md(ui.section("Recommended for you", "", "sparkles"))
    ids, reasons = hybrid_top(user_ratings)
    show_grid(ids, reasons)


def taste_groups():
    md(ui.page_header("users", "K-Means clustering", "Taste Groups",
                      "Each user is described by the share of each genre in their ratings; K-Means (k = 4) groups similar users."))
    labels, names = groups["labels"], groups["names"]
    sizes = labels.value_counts().sort_index()
    sdf = pd.DataFrame({"group": [names[g] for g in sizes.index], "users": sizes.values})
    above = groups["share"].groupby(labels).mean() - groups["share"].mean()
    md(ui.group_cards([(names[g], sizes[g], "most above average: " + ", ".join(above.loc[g].sort_values(ascending=False).index[:2]))
                       for g in sizes.index], T["chart"]))
    c1, c2 = st.columns(2, gap="medium")
    with c1, st.container(key="card_dist"):
        md(ui.section("Cluster distribution", "users per group", small=True))
        st.altair_chart(chart(alt.Chart(sdf).mark_arc(innerRadius=70, stroke=T["card"], strokeWidth=3).encode(
            theta="users:Q", color=alt.Color("group:N", scale=alt.Scale(range=T["chart"]), legend=alt.Legend(title=None)),
            tooltip=["group", "users"]), 300), width="stretch")
    with c2, st.container(key="card_pca"):
        md(ui.section("Cluster visualization", "PCA of the 18 genre features", small=True))
        pdf = pd.DataFrame({"PC1": D["pca_xy"][:, 0], "PC2": D["pca_xy"][:, 1], "group": [names[g] for g in labels.values]})
        st.altair_chart(chart(alt.Chart(pdf).mark_circle(size=34, opacity=0.75).encode(
            x="PC1:Q", y="PC2:Q", color=alt.Color("group:N", scale=alt.Scale(range=T["chart"]), legend=alt.Legend(title=None)),
            tooltip=["group"]), 300), width="stretch")
    with st.container(key="card_pref"):
        c3, _ = st.columns([1, 2])
        g = c3.selectbox("Choose a group", sorted(names), format_func=lambda x: names[x], key="tg_group")
        diff = ((groups["share"].groupby(labels).mean() - groups["share"].mean()).loc[g] * 100).round(1)
        ddf = pd.DataFrame({"genre": diff.index, "difference": diff.values})
        md(ui.section("Genre preferences", "percentage points above or below the average user", small=True))
        st.altair_chart(chart(alt.Chart(ddf).mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("genre:N", sort="-y", title=None, axis=alt.Axis(labelAngle=-40)), y=alt.Y("difference:Q", title="points"),
            color=alt.condition("datum.difference > 0", alt.value(T["primary"]), alt.value(T["chart"][5])),
            tooltip=["genre", "difference"]), 260), width="stretch")
    md(ui.section(f"Most loved by {names[g]}", "weighted rating inside this group only", "heart"))
    wr = cm.group_popular(ratings, groups, g, items)
    top = np.argsort(-wr)[:10]
    show_grid([items[k] for k in top], [f"group WR {wr[k]:.2f}" for k in top])


def evaluation():
    md(ui.page_header("trend", "Model evaluation", "Evaluation",
                      "Real results from the executed notebooks 03, 04 and 06 (same train/test split for every method)."))
    rp = pd.DataFrame(results["rating_prediction"])
    tk = pd.DataFrame(results["top_10"])
    best = tk.sort_values("Precision@10", ascending=False).iloc[0]
    md(ui.stats([
        ("gauge", f"{rp['RMSE'].min():.4f}", "Best RMSE", rp.sort_values("RMSE").iloc[0]["method"]),
        ("gauge", f"{rp['MAE'].min():.4f}", "Best MAE", rp.sort_values("MAE").iloc[0]["method"]),
        ("target", f"{best['Precision@10']:.3f}", "Best Precision@10", best["method"]),
        ("check", f"{tk.set_index('method').loc['Hybrid (final)', 'Recall@10']:.3f}", "Hybrid Recall@10", "267 unseen users"),
    ]))
    c1, c2 = st.columns(2, gap="medium")
    with c1, st.container(key="card_rmse"):
        md(ui.section("Rating prediction: RMSE", "20,167 hidden ratings · lower is better", small=True))
        st.altair_chart(chart(alt.Chart(rp).mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("RMSE:Q", scale=alt.Scale(domain=[0.8, 1.05])), x2=alt.datum(0.8),
            y=alt.Y("method:N", sort="-x", title=None),
            color=alt.condition(alt.datum.method == "Matrix factorization", alt.value(T["chart"][4]), alt.value(T["primary"])),
            tooltip=["method", "RMSE", "MAE"])), width="stretch")
    with c2, st.container(key="card_prec"):
        md(ui.section("Top-10 quality: Precision@10", "higher is better", small=True))
        st.altair_chart(chart(alt.Chart(tk).mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("Precision@10:Q"), y=alt.Y("method:N", sort="-x", title=None),
            color=alt.condition(alt.datum.method == "Hybrid (final)", alt.value(T["chart"][4]), alt.value(T["primary"])),
            tooltip=list(tk.columns))), width="stretch")
    c3, c4 = st.columns(2, gap="medium")
    with c3, st.container(key="card_cov"):
        md(ui.section("Coverage", "% of candidate movies ever shown", small=True))
        st.altair_chart(chart(alt.Chart(tk).mark_bar(color=T["primary2"], cornerRadiusEnd=4).encode(
            x="Coverage %:Q", y=alt.Y("method:N", sort="-x", title=None), tooltip=["method", "Coverage %"]), 240),
            width="stretch")
    with c4, st.container(key="card_div"):
        md(ui.section("Diversity", "1 − Jaccard similarity of genres in a top-10 list", small=True))
        st.altair_chart(chart(alt.Chart(tk).mark_bar(color=T["chart"][3], cornerRadiusEnd=4).encode(
            x="Diversity:Q", y=alt.Y("method:N", sort="-x", title=None), tooltip=["method", "Diversity"]), 240),
            width="stretch")

    with st.container(key="card_tk"):
        md(ui.section("Comparison of recommendation methods", "top-10 lists on held-out users", small=True))
        tk_show = tk.copy()
        for c in ["Precision@10", "Recall@10", "Diversity"]:
            tk_show[c] = tk_show[c].map(lambda v: f"{v:.3f}")
        tk_show["Coverage %"] = tk_show["Coverage %"].map(lambda v: f"{v:.1f}")
        tk_show.columns = ["Method", "Precision@10", "Recall@10", "Coverage %", "Diversity"]
        md(ui.table(tk_show, num_cols=tk_show.columns[1:], highlight="Hybrid (final)"))
    c5, c6 = st.columns([1.2, 1], gap="medium")
    with c5, st.container(key="card_rp"):
        md(ui.section("Rating prediction errors", "RMSE and MAE on the same 20,167 hidden ratings", small=True))
        rp_show = rp.copy()
        rp_show["RMSE"] = rp_show["RMSE"].map(lambda v: f"{v:.4f}")
        rp_show["MAE"] = rp_show["MAE"].map(lambda v: "not computed" if pd.isna(v) else f"{v:.4f}")
        rp_show.columns = ["Method", "RMSE", "MAE"]
        md(ui.table(rp_show, num_cols=("RMSE", "MAE"), highlight="Matrix factorization"))
    with c6, st.container(key="card_k"):
        kn = pd.DataFrame(results["k_neighbours"])
        md(ui.section("Effect of k in item-item CF + baseline", "RMSE for different numbers of neighbours", small=True))
        st.altair_chart(chart(alt.Chart(kn).mark_line(point=alt.OverlayMarkDef(size=60, filled=True), color=T["primary"],
                                                      strokeWidth=2.5).encode(
            x=alt.X("k:O", axis=alt.Axis(labelAngle=0)), y=alt.Y("RMSE:Q", scale=alt.Scale(zero=False)),
            tooltip=["k", "RMSE"]), 250), width="stretch")
    md(ui.note("<b>Reading the results:</b> matrix factorization predicts star ratings best, but the hybrid gives "
               "the best top-10 lists (Precision@10 0.184 vs 0.118 for popularity) while showing 6× more different movies than "
               "popularity."))
    with st.expander("How the metrics are defined"):
        md(ui.table(pd.DataFrame({
            "Metric": ["RMSE", "MAE", "Precision@10", "Recall@10", "Coverage", "Diversity"],
            "Meaning": ["√ mean of (predicted − real rating)²: big errors count more",
                        "mean of |predicted − real rating|",
                        "liked test movies in the top 10 ÷ 10",
                        "liked test movies in the top 10 ÷ all liked test movies",
                        "different movies recommended to all users ÷ candidate movies",
                        "1 − average Jaccard similarity of genres between movies in one list"]})))


# Navigation
PAGES = [
    st.Page(home, title="Home", icon=":material/home:", url_path="home", default=True),
    st.Page(explore, title="Explore Data", icon=":material/bar_chart:", url_path="explore-data"),
    st.Page(top_movies, title="Top Movies", icon=":material/trophy:", url_path="top-movies"),
    st.Page(similar, title="Similar Movies", icon=":material/movie:", url_path="similar-movies"),
    st.Page(for_you, title="For You", icon=":material/favorite:", url_path="for-you"),
    st.Page(new_user, title="New User", icon=":material/person_add:", url_path="new-user"),
    st.Page(taste_groups, title="Taste Groups", icon=":material/groups:", url_path="taste-groups"),
    st.Page(evaluation, title="Evaluation", icon=":material/trending_up:", url_path="evaluation"),
]
current = st.navigation(PAGES, position="hidden")

# "Similar →" on any movie card: open Similar Movies for that movie (same route as the top search)
if "movie" in st.query_params:
    try:
        mid = int(st.query_params["movie"])
        if mid in known.index:
            st.session_state.goto_movie = known.loc[mid, "title"]
    except ValueError:
        pass
    del st.query_params["movie"]

with st.sidebar:
    md(ui.logo())
    for n, p in enumerate(PAGES):
        with st.container(key=f"nav{n}_on" if p.title == current.title else f"nav{n}"):
            st.page_link(p, label=p.title, icon=p.icon)
    md('<div class="sep"></div>')
    with st.container(key="cta"):
        md(ui.CTA)
        st.page_link(PAGES[5], label="Get Started", icon=":material/person_add:")


# Top bar: search and light/dark mode
def on_search():
    if st.session_state.get("global_search"):
        st.session_state.goto_movie = st.session_state.global_search
        st.session_state.global_search = None


def toggle_mode():
    st.session_state.mode = "dark" if st.session_state.mode == "light" else "light"
    st.query_params["mode"] = st.session_state.mode


with st.container(key="topbar"):
    _, s_col, m_col, _ = st.columns([1, 5.6, 0.42, 1], vertical_alignment="center")
    with s_col:
        st.selectbox("Search", list(known.sort_values("count", ascending=False)["title"]), index=None, key="global_search",
                     placeholder="Search for movies...", label_visibility="collapsed", on_change=on_search)
    with m_col:
        with st.container(key="mode"):
            st.button("☾" if st.session_state.mode == "light" else "☀", on_click=toggle_mode, help="Switch light / dark mode")

if st.session_state.get("goto_movie") and current.url_path != "similar-movies":
    st.switch_page(PAGES[3])

current.run()
md(ui.footer())
