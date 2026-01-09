# import streamlit as st
# import random

# def init_variable():
#     global MAXIMUM_ATTEMPT
#     global attemp_number 
    
#     MAXIMUM_ATTEMPT = 7
#     attemp_number = 0


# def show_header():
#     col1, col2, col3 = st.columns(3)
    
#     with col1:
#         st.title(f"Maximum attempt: {MAXIMUM_ATTEMPT}")
#     with col2:
#         st.title("Between 0 and 100")
#     with col3:
#         st.title(f"Attemp: {attemp_number}")

# st.title("Guess Secret Number")
# init_variable()
# show_header()



# user_name = st.text_input("What's your name?")

# # say hello user
# if st.button("Say Hello"):
#     # check empty username
#     if not user_name:
#         st.error("Username is not empty!", icon="🚨")
#     else:
#         st.write(f"Hello, {user_name}!")
#         st.balloons()

# # if play game, save score to database 

# def getsecretnumber():
#     return random.randint(1,100)

# # show button get secret number
# secret_number = -1

# if st.button("Get secret number"):
#     secret_number = getsecretnumber()

# print(secret_number)


### CHATGPT code generate

import streamlit as st
import random
import sqlite3
import time

# Constant variable
# ==========================
# GLOBAL CONSTANTS
# ==========================
MAX_NUMBER = 100
MIN_NUMBER = 0
DB_NAME = "game.db"
MILLISECONDS = 100

# ==========================
# DATABASE SETUP
# ==========================
conn = sqlite3.connect(DB_NAME, check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    attempts INTEGER,
    max_number INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()

# ==========================
# SCOREBOARD
# ==========================

def leaderboard():

    st.markdown("---")
    st.subheader("🏆 Leaderboard")

    scores = cursor.execute("""
    SELECT username, attempts, created_at
    FROM players
    ORDER BY attempts ASC
    LIMIT 5
    """).fetchall()

    for i, row in enumerate(scores, start=1):
        st.write(f"{i}. **{row[0]}** – {row[1]} attempts")
# ----------------------------
# Page config
# ----------------------------
st.set_page_config(
    page_title="Guess the Number",
    page_icon="🎯",
    layout="centered"
)

# ----------------------------
# Initialize session state
# ----------------------------
if "secret_number" not in st.session_state:
    st.session_state.secret_number = random.randint(0, MAX_NUMBER)
    print("start game .....")
    st.session_state.attempts = 0
    st.session_state.min_attempts = None
    st.session_state.message = "Start guessing..."

# ----------------------------
# Custom CSS (UI styling)
# ----------------------------
st.markdown("""
<style>
body {
    background: linear-gradient(to bottom, #7fe3d6, #e8d9f1);
}
.pixel-text {
    font-family: 'Courier New', monospace;
    font-weight: bold;
}
.center {
    text-align: center;
}
.big-box {
    background-color: yellow;
    color: black;
    font-size: 48px;
    font-weight: bold;
    width: 120px;
    height: 120px;
    margin: auto;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid black;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------
# Header
# ----------------------------
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"🏆 **Minimum attempt:** {st.session_state.min_attempts or 0}")

with col2:
    #st.markdown("<div class='center'>⬅️ <b>Between {MIN_NUMBER} and {MAX_NUMBER}}</b> ➡️</div>", unsafe_allow_html=True) # modified from 20 - 100
    st.markdown(f"<h4 class='center pixel'>🎯 Guess The Number ({MIN_NUMBER}–{MAX_NUMBER})</h4>", unsafe_allow_html=True)
with col3:
    st.markdown(f"💯 **Attempt:** {st.session_state.attempts}")

st.markdown("---")

# ==========================
# USERNAME INPUT
# ==========================
username = st.text_input("👤 Enter your username")
if not username:
    st.warning("Please enter a username to start.")
    leaderboard()
    st.stop()
else:
    st.write(f"Hello, {username}!")

# ----------------------------
# Secret box
# ----------------------------
st.markdown("<div class='big-box'>?</div>", unsafe_allow_html=True)

# ----------------------------
# Game title
# ----------------------------
st.markdown("<h2 class='center pixel-text'>Guess the number!</h2>", unsafe_allow_html=True)

# ----------------------------
# Input
# ----------------------------
guess = st.number_input(
    "",
    min_value=0,
    max_value=MAX_NUMBER,
    step=1,
    label_visibility="collapsed"
)

# ----------------------------
# Check button
# ----------------------------
if st.button("Check"):
    st.session_state.attempts += 1
    time.sleep(MILLISECONDS/1000.0)

    if guess < st.session_state.secret_number:
        st.session_state.message = "📉 Too low!"
        st.audio("sounds/wrong.mp3", autoplay=True)
    elif guess > st.session_state.secret_number:
        st.session_state.message = "📈 Too high!"
        st.audio("sounds/wrong.mp3", autoplay=True)
    else:
        st.session_state.message = "🎉 Correct! You guessed the number!"
        st.audio("sounds/win.mp3", autoplay=True)

        # 🎯 Save to database
        cursor.execute(
            "INSERT INTO players (username, attempts, max_number) VALUES (?, ?, ?)",
            (username, st.session_state.attempts, MAX_NUMBER)
        )
        conn.commit()

        # 🎉 Animation
        st.balloons()

        if (
            st.session_state.min_attempts is None or
            st.session_state.attempts < st.session_state.min_attempts
        ):
            st.session_state.min_attempts = st.session_state.attempts

        # leaderboard
        leaderboard()

# ----------------------------
# Status message
# ----------------------------
st.markdown(
    f"<p class='center pixel-text'>🍬 {st.session_state.message}</p>",
    unsafe_allow_html=True
)

# ----------------------------
# Restart button
# ----------------------------
if st.button("Restart"):
    st.session_state.secret_number = random.randint(MIN_NUMBER, MAX_NUMBER)
    st.session_state.attempts = 0
    st.session_state.message = "Start guessing..."

