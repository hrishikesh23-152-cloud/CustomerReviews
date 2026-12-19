
import json
import urllib.error
import urllib.request
from db import (
    save_review,
    get_reviews as fetch_reviews,
    delete_review,
    delete_all_reviews,
)

import pandas as pd
import streamlit as st

API_URL = "http://127.0.0.1:8000/analyze_review"

LABEL_STYLE = {
    "positive": ("Positive", "green"),
    "negative": ("Negative", "red"),
    "neutral": ("Neutral", "gray"),
}


def analyze_review(text: str) -> dict:
    body = json.dumps({"text": text}).encode()
    request = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=90) as response:
        payload = json.loads(response.read().decode())

    if isinstance(payload, str):
        payload = json.loads(payload)

    return payload


st.set_page_config(
    page_title="Customer Review Analyzer",
    page_icon="★",
    layout="wide"
)

if "reviews" not in st.session_state:
    st.session_state.reviews = []


st.title("★ Customer Review Analyzer")
st.caption("Analyze customer feedback using AI-powered sentiment analysis.")

raw_input = st.text_area(
    "Enter customer reviews",
    height=180,
    placeholder=(
        "Alice: The headphones arrived quickly and sound excellent.\n"
        "Bob: The case feels cheap and broke after a week.\n"
        "Average product, does the job."
    ),
)

if st.button("Analyze Reviews", type="primary"):
    lines = [
        line.strip()
        for line in raw_input.splitlines()
        if line.strip()
    ]

    if not lines:
        st.warning("Please enter at least one review.")
    else:
        progress = st.progress(0, text="Analyzing reviews...")

        for idx, line in enumerate(lines, start=1):

            if ":" in line:
                name, text = line.split(":", 1)
                name = name.strip() or f"Review {idx}"
                text = text.strip()
            else:
                name = f"Review {idx}"
                text = line

            if not text:
                continue

            try:
                result = analyze_review(text)

                label = str(result.get("label", "neutral")).lower()
                score = int(result.get("score", 0))
                theme = str(result.get("theme", "other")).replace(
                    "_", " "
                ).title()

                st.session_state.reviews.append({
                    "Name": name,
                    "Review": text,
                    "Sentiment": LABEL_STYLE.get(
                        label, (label.title(), "gray")
                    )[0],
                    "Rating": f"{score}/5",
                    "Theme": theme,
                })

            except urllib.error.HTTPError as error:
                detail = error.read().decode(errors="replace")
                st.error(f"API Error {error.code}: {detail}")
                break

            except urllib.error.URLError:
                st.error(
                    "Cannot connect to API. "
                    "Start FastAPI on port 8000."
                )
                break

            except (json.JSONDecodeError, TypeError, KeyError, ValueError):
                st.error(f"Invalid response for {name}.")
                break

            progress.progress(
                idx / len(lines),
                text=f"Analyzed {idx} of {len(lines)}"
            )

        progress.empty()


# Dashboard metrics
reviews = st.session_state.reviews

st.subheader("Analysis Dashboard")

if reviews:
    positive = sum(r["Sentiment"] == "Positive" for r in reviews)
    negative = sum(r["Sentiment"] == "Negative" for r in reviews)
    neutral = sum(r["Sentiment"] == "Neutral" for r in reviews)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Reviews", len(reviews))
    col2.metric("Positive", positive)
    col3.metric("Negative", negative)
    col4.metric("Neutral", neutral)

    st.divider()

    st.subheader("Customer Review Results")

    df = pd.DataFrame(reviews)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Name": st.column_config.TextColumn("Customer"),
            "Review": st.column_config.TextColumn(
                "Review",
                width="large"
            ),
            "Sentiment": st.column_config.TextColumn("Sentiment"),
            "Rating": st.column_config.TextColumn("Rating"),
            "Theme": st.column_config.TextColumn("Theme"),
        }
    )

    if st.button("Clear Reviews"):
        st.session_state.reviews = []
        st.rerun()

else:
    st.info("No reviews analyzed yet. Enter reviews above to get started.")


# Save reviews to SQLite
if st.button("Save Reviews"):
    if st.session_state.reviews:
        save_review(st.session_state.reviews)
        st.success("Reviews saved successfully!")
    else:
        st.warning("No reviews available to save.")


# Fetch reviews from SQLite
if st.button("Get Reviews"):
    stored_reviews = fetch_reviews()

    st.session_state.reviews = stored_reviews

    st.success("Reviews loaded successfully!")
    st.rerun()

# Delete review from SQLite
if st.button("Delete All Reviews"):
    if st.session_state.reviews:
        delete_all_reviews()
        st.success("All reviews deleted successfully!")
    else:
        st.warning("No reviews available to delete.")
