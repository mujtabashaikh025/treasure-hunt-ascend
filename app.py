import streamlit as st
import qrcode
from io import BytesIO
import database as db
from clues import TEAM_CLUES, TOTAL_CLUES
import cv2
import numpy as np
from PIL import Image
import pandas as pd

st.set_page_config(page_title="ASCEND ESPORT PRESENTS", page_icon="🎮", layout="centered")

# --- Custom Styling ---
st.markdown("""
<style>
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    .clue-box {
        background-color: #1E2329;
        border-left: 5px solid #00FF41;
        padding: 20px;
        border-radius: 5px;
        margin: 20px 0;
        font-family: 'Courier New', Courier, monospace;
    }
    .neon-text {
        color: #00FF41;
        text-shadow: 0 0 5px #00FF41;
        text-align: center;
    }
    .sub-neon {
        color: #B200FF;
        text-align: center;
        margin-bottom: 30px;
    }
</style>
""", unsafe_allow_html=True)

# --- State Management ---
if 'team' not in st.session_state:
    st.session_state.team = None

if 'current_clue' not in st.session_state:
    st.session_state.current_clue = 1

if 'admin' not in st.session_state:
    st.session_state.admin = False

TEAMS = ["Team Alpha", "Team Beta", "Team Gamma"]
TEAM_PASSWORDS = {
    "Team Alpha": "AlphaWarrior",
    "Team Beta": "BetaWarrior",
    "Team Gamma": "GammaWarrior"
}

def render_leaderboard():
    st.divider()
    st.subheader("Live Leaderboard")
    teams_data = db.get_all_teams()
    
    if teams_data:
        for t in sorted(teams_data, key=lambda x: x['team_id']):
            team_name = t['team_id']
            clues_solved = min(t['current_clue'], TOTAL_CLUES)
            progress_pct = clues_solved / TOTAL_CLUES
            
            st.markdown(f"<span style='color:#00FF41; font-weight:bold;'>{team_name}</span> - {clues_solved}/{TOTAL_CLUES} clues", unsafe_allow_html=True)
            st.progress(progress_pct)

def render_admin_panel():
    st.divider()
    with st.expander("Admin Panel"):
        if not st.session_state.admin:
            admin_user = st.text_input("Admin Username")
            admin_pass = st.text_input("Admin Password", type="password")
            if st.button("Login as Admin"):
                if admin_user == "admin" and admin_pass == "admind":
                    st.session_state.admin = True
                    st.rerun()
                else:
                    st.error("Invalid credentials")
        else:
            st.success("Logged in as Admin")
            if st.button("Logout"):
                st.session_state.admin = False
                st.rerun()
            
            st.warning("Danger Zone")
            if st.button("Clear / Reset Leaderboard Data", type="primary"):
                db.reset_all_teams()
                if 'team' in st.session_state:
                    st.session_state.team = None
                if 'current_clue' in st.session_state:
                    st.session_state.current_clue = 1
                st.rerun()

# --- Header Section ---
col1, col2, col3 = st.columns(3)
with col1:
    try:
        st.image("white-logo.png", use_container_width=True)
    except:
        pass
with col2:
    try:
        st.image("infinia.webp", use_container_width=True)
    except:
        pass
with col3:
    try:
        st.image("danube.svg", use_container_width=True)
    except:
        pass

st.markdown("<h1 class='neon-text'>ASCEND ESPORT PRESENTS</h1>", unsafe_allow_html=True)
st.markdown("<h3 class='sub-neon'>Treasure Hunt : Unlock Your AI Skills</h3>", unsafe_allow_html=True)

# --- Student View ---
# Team Onboarding
if not st.session_state.team:
    st.subheader("Welcome! Identify your team.")
    with st.form("login_form"):
        selected_team = st.selectbox("Select your team:", [""] + TEAMS)
        team_password = st.text_input("Team Password", type="password")
        submit = st.form_submit_button("Start Game")
        
        if submit:
            if not selected_team:
                st.error("Please select a team.")
            elif TEAM_PASSWORDS.get(selected_team) != team_password:
                st.error("Incorrect password for the selected team.")
            else:
                st.session_state.team = selected_team
                # Fetch their current progress from DB
                progress = db.get_team_progress(selected_team)
                if progress:
                    st.session_state.current_clue = progress
                else:
                    st.session_state.current_clue = 1
                    db.update_team_progress(selected_team, 1)
                st.rerun()
    
    render_leaderboard()
    render_admin_panel()
    st.stop()
    
# Main Game Screen
st.success(f"**Logged in as: {st.session_state.team}**")

current_clue_num = st.session_state.current_clue

if current_clue_num > TOTAL_CLUES:
    st.balloons()
    st.success("Congratulations! You have completed the AI Treasure Hunt!")
else:
    clue_data = TEAM_CLUES[st.session_state.team][current_clue_num]
    
    st.markdown(f"### Clue {current_clue_num}: {clue_data['title']}")
    st.markdown(f"""
    <div class="clue-box">
        {clue_data['riddle']}
    </div>
    """, unsafe_allow_html=True)
    
    with st.expander("Need a hint? (Ask an AI)"):
        st.write(f"Prompt suggestion: *{clue_data['hint']}*")
        
    # In-App QR Scanner for the NEXT clue
    st.divider()
    st.subheader("Found the QR Code? Scan it here!")
    st.info("Take a picture of the QR code using your camera to unlock the next question.")
    
    camera_image = st.camera_input("Scan Next Clue")
    
    if camera_image is not None:
        # Convert the uploaded image to OpenCV format
        bytes_data = camera_image.getvalue()
        cv2_img = cv2.imdecode(np.frombuffer(bytes_data, np.uint8), cv2.IMREAD_COLOR)
        
        # Detect and decode the QR code
        detector = cv2.QRCodeDetector()
        data, bbox, _ = detector.detectAndDecode(cv2_img)
        
        if data:
            team_prefix = st.session_state.team.split(" ")[1].upper() # e.g. "ALPHA"
            
            if "_" in data:
                scanned_prefix, scanned_clue_num_str = data.split("_", 1)
                try:
                    scanned_clue_num = int(scanned_clue_num_str)
                    if scanned_prefix != team_prefix:
                        st.error(f"Wait a minute... this QR code belongs to Team {scanned_prefix.title()}! Keep searching for your own clue.")
                    elif scanned_clue_num == current_clue_num:
                        next_clue = current_clue_num + 1
                        st.success(f"QR Code verified! Moving to Clue {next_clue}...")
                        st.session_state.current_clue = next_clue
                        db.update_team_progress(st.session_state.team, next_clue)
                        st.rerun()
                    elif scanned_clue_num < current_clue_num:
                        st.warning("You already solved this clue!")
                    else:
                        st.error("You skipped a clue! Solve the current one first.")
                except ValueError:
                    st.error("Invalid QR Code format.")
            else:
                st.error("This is not a valid Treasure Hunt QR code.")
        else:
            st.error("No QR Code detected in the image. Please try again and ensure the code is clear and well-lit.")

render_leaderboard()
render_admin_panel()

