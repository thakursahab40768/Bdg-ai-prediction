import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="GBGM Smart Predictor v3", layout="wide")

# ----------------------------
# INITIAL SETUP
# ----------------------------
if "data" not in st.session_state:
    st.session_state.data = [3,8,8,7,3,0,8,0,0,4,1,6,2,2,1,3,1,0,9,9,6,4,8,4,5,4,1,1,4,3,8,1,7,1,8,5,4,5,5,3,8,7,3,9,5,2,7,6,2,7,1,7]

if "predictions" not in st.session_state:
    st.session_state.predictions = []
if "correct" not in st.session_state:
    st.session_state.correct = 0
if "total" not in st.session_state:
    st.session_state.total = 0
if "color_correct" not in st.session_state:
    st.session_state.color_correct = 0
if "big_small_correct" not in st.session_state:
    st.session_state.big_small_correct = 0

# ----------------------------
# PREDICTION FUNCTION
# ----------------------------
def smart_predict(data):
    unique_nums = list(range(10))
    freq = {i: data.count(i) for i in unique_nums}
    trans = {i: {j: 0 for j in unique_nums} for i in unique_nums}

    for i in range(len(data) - 1):
        trans[data[i]][data[i + 1]] += 1

    last = data[-1]
    next_counts = trans[last]
    total_next = sum(next_counts.values())

    if total_next == 0:
        next_probs = {i: 1 / 10 for i in unique_nums}
    else:
        next_probs = {i: next_counts[i] / total_next for i in unique_nums}

    max_seen = max(freq.values())
    rarity_score = {i: (max_seen - freq[i] + 1) for i in unique_nums}

    recency_score = {}
    for i in unique_nums:
        try:
            recency_score[i] = len(data) - max(idx for idx, val in enumerate(data) if val == i)
        except ValueError:
            recency_score[i] = len(data)

    streak_num = data[-1]
    streak_len = 1
    for i in range(len(data) - 2, -1, -1):
        if data[i] == streak_num:
            streak_len += 1
        else:
            break
    streak_boost = {i: 1.2 if i == streak_num and streak_len >= 2 else 1 for i in unique_nums}

    final_score = {}
    for i in unique_nums:
        final_score[i] = (
            0.45 * next_probs[i]
            + 0.25 * (rarity_score[i] / max(rarity_score.values()))
            + 0.20 * (recency_score[i] / max(recency_score.values()))
        ) * streak_boost[i]

    predicted = max(final_score, key=final_score.get)
    confidence = final_score[predicted] / sum(final_score.values())
    return predicted, round(confidence * 100, 2), final_score

# ----------------------------
# HELPER FUNCTIONS
# ----------------------------
def get_color(num):
    if num in [1,3,7,9]:
        return "Red"
    elif num in [2,4,6,8]:
        return "Green"
    else:
        return "Violet"

def get_big_small(num):
    return "Big" if num >= 5 else "Small"

# ----------------------------
# UI LAYOUT
# ----------------------------
st.title("🎯 GBGM Smart Predictor v3")
st.markdown("Now includes Color & Big/Small prediction with accuracy tracking!")

col1, col2 = st.columns([1, 1.5])

# ---- Prediction Panel ----
with col1:
    new_value = st.number_input("Enter Latest Result (0–9):", min_value=0, max_value=9, step=1)

    if st.button("Add & Predict"):
        st.session_state.data.append(new_value)

        if st.session_state.predictions:
            last_pred = st.session_state.predictions[-1]["number"]
            last_color = st.session_state.predictions[-1]["color"]
            last_bs = st.session_state.predictions[-1]["big_small"]

            st.session_state.total += 1
            if last_pred == new_value:
                st.session_state.correct += 1
            if last_color == get_color(new_value):
                st.session_state.color_correct += 1
            if last_bs == get_big_small(new_value):
                st.session_state.big_small_correct += 1

        predicted, conf, _ = smart_predict(st.session_state.data)
        st.session_state.predictions.append({
            "number": predicted,
            "confidence": conf,
            "color": get_color(predicted),
            "big_small": get_big_small(predicted)
        })

        st.success(f"✅ Added {new_value} | Predicted Next: {predicted} ({conf}% confidence)")

    if st.session_state.data:
        predicted, conf, _ = smart_predict(st.session_state.data)
        color = get_color(predicted)
        bs = get_big_small(predicted)

        st.metric(label="🎲 Predicted Number", value=predicted)
        st.metric(label="🎨 Predicted Color", value=color)
        st.metric(label="📏 Predicted Big/Small", value=bs)
        st.metric(label="Confidence", value=f"{conf}%")

    if st.session_state.total > 0:
        num_acc = round((st.session_state.correct / st.session_state.total) * 100, 2)
        color_acc = round((st.session_state.color_correct / st.session_state.total) * 100, 2)
        bs_acc = round((st.session_state.big_small_correct / st.session_state.total) * 100, 2)

        st.metric(label="🎯 Number Accuracy", value=f"{num_acc}%")
        st.metric(label="🎨 Color Accuracy", value=f"{color_acc}%")
        st.metric(label="📏 Big/Small Accuracy", value=f"{bs_acc}%")

# ---- Analysis Panel ----
with col2:
    df = pd.DataFrame(st.session_state.data, columns=["Number"])
    freq_df = df["Number"].value_counts().sort_index()

    st.subheader("📊 Frequency Trend")
    st.bar_chart(freq_df)

    streaks = []
    current = df["Number"].iloc[0]
    count = 1
    for val in df["Number"].iloc[1:]:
        if val == current:
            count += 1
        else:
            streaks.append(count)
            count = 1
            current = val
    streaks.append(count)

    st.subheader("🔥 Streak Length Distribution")
    fig, ax = plt.subplots()
    ax.plot(streaks, marker='o')
    ax.set_xlabel("Streak Index")
    ax.set_ylabel("Streak Length")
    st.pyplot(fig)

st.divider()
st.subheader("🧠 Data History")
st.write(st.session_state.data)
          
