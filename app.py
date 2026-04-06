import streamlit as st
import pandas as pd
from utils.data_loader import load_data
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="IPL DATA Analysis (2008-2025) ",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF4B4B;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .info-text {
        font-size: 1.1rem;
        line-height: 1.6;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        margin: 1rem 0;
        transition: transform 0.3s;
    }
    .feature-card:hover {
        transform: translateY(-5px);
    }
</style>
""", unsafe_allow_html=True)


# Load data with error handling
@st.cache_resource
def init_data():
    try:
        ball, matches, players, teams = load_data()
        return ball, matches, players, teams
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None, None, None, None


# Initialize data
ball, matches, players, teams = init_data()

# Sidebar with navigation and filters
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/cricket.png", width=80)
    st.markdown("## IPL DATA Analysis (2008-2025)")
    st.markdown("---")

    st.markdown("### 📊 Navigation")
    st.page_link("app.py", label="Performance", icon="📊")
    st.page_link("pages/Player_Profile.py", label="Player Profile", icon="👤")
    st.page_link("pages/Batter_Analysis.py", label="Batter Analysis", icon="🏏")
    st.page_link("pages/Bowler_Analysis.py", label="Bowler Analysis", icon="🎯")
    st.page_link("pages/Team_Analysis.py", label="Team Analysis", icon="🏆")
    st.page_link("pages/Season_Analysis.py", label="Season Analysis", icon="📅")
    st.page_link("pages/Advanced_Stats.py", label="Advanced Stats", icon="📈")
    st.page_link("pages/Player_Comparison.py", label="Player Comparison", icon="⚖️")
    st.page_link("pages/Match_Predictor.py", label="Match Predictor", icon="🔮")
    st.page_link("pages/Reports.py", label="Reports", icon="📄")

    st.markdown("---")

    # Quick filters
    st.markdown("### 🔍 Quick Filters")

    if matches is not None and 'season' in matches.columns:
        seasons = sorted(matches['season'].dropna().unique())
        selected_season = st.selectbox("Season", ["All"] + list(seasons))

    if ball is not None and 'batsman' in ball.columns:
        batsmen = ball['batsman'].dropna().unique()
        selected_player = st.selectbox("Player", ["All"] + sorted(batsmen)[:50])

# Main App
st.markdown('<div class="main-header">🏏 IPL Analytics Dashboard</div>', unsafe_allow_html=True)

if ball is not None and matches is not None:
    # Welcome message with stats
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        st.markdown("""
        <div class="info-text">
        Welcome to the comprehensive IPL Analytics Platform! This dashboard provides in-depth analysis of 
        Indian Premier League matches, players, and teams from 2008 to 2025.
        </div>
        """, unsafe_allow_html=True)

    with col2:
        total_matches = matches.shape[0]
        st.metric("📊 Total Matches", f"{total_matches:,}")

    with col3:
        seasons_count = len(matches['season'].unique()) if 'season' in matches.columns else 0
        st.metric("📅 Seasons", f"{seasons_count}")

    st.markdown("---")

    # Feature cards
    st.subheader("🎯 Key Features")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
        <div class="feature-card">
        <h3>🏏 Player Analysis</h3>
        <p>Detailed batting and bowling statistics, season-wise performance, and head-to-head records</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
        <h3>🏆 Team Analysis</h3>
        <p>Team performance metrics, head-to-head records, and venue statistics</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature-card">
        <h3>📈 Advanced Stats</h3>
        <p>Strike rates, economy rates, powerplay analysis, and consistency metrics</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class="feature-card">
        <h3>🔮 Match Predictor</h3>
        <p>ML-based match outcome predictions using historical data</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Quick Stats Overview
    st.subheader("📈 Quick Statistics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_runs = ball['runs_batsman'].sum() if 'runs_batsman' in ball.columns else 0
        st.metric("Total Runs", f"{total_runs:,}")

    with col2:
        total_wickets = ball['is_wicket'].sum() if 'is_wicket' in ball.columns else 0
        st.metric("Total Wickets", f"{total_wickets:,}")

    with col3:
        total_sixes = ball[ball['runs_batsman'] == 6].shape[0] if 'runs_batsman' in ball.columns else 0
        st.metric("Total Sixes", f"{total_sixes:,}")

    with col4:
        total_fours = ball[ball['runs_batsman'] == 4].shape[0] if 'runs_batsman' in ball.columns else 0
        st.metric("Total Fours", f"{total_fours:,}")

    # Recent Trends
    st.markdown("---")
    st.subheader("📊 Recent Trends")

    col1, col2 = st.columns(2)

    with col1:
        if 'season' in ball.columns and 'runs_batsman' in ball.columns:
            season_runs = ball.groupby('season')['runs_batsman'].sum().reset_index()
            fig = px.line(season_runs, x='season', y='runs_batsman',
                          title='Total Runs by Season', markers=True)
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        if 'season' in ball.columns and 'is_wicket' in ball.columns:
            season_wickets = ball[ball['is_wicket'] == True].groupby('season').size().reset_index(name='wickets')
            fig = px.line(season_wickets, x='season', y='wickets',
                          title='Total Wickets by Season', markers=True)
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

    # Sample Data Preview
    with st.expander("📋 View Recent Matches"):
        if 'match_date' in matches.columns:
            recent = matches.sort_values('match_date', ascending=False).head(10)
        else:
            recent = matches.head(10)

        display_cols = ['match_id', 'team1', 'team2', 'winner',
                        'season'] if 'winner' in matches.columns else matches.columns[:5]
        st.dataframe(recent[display_cols])

    # Quick Stats Summary
    st.markdown("---")
    st.subheader("🏆 IPL Records")

    col1, col2 = st.columns(2)

    with col1:
        if ball is not None and 'batsman' in ball.columns and 'runs_batsman' in ball.columns:
            top_scorer = ball.groupby('batsman')['runs_batsman'].sum().sort_values(ascending=False).head(1)
            if not top_scorer.empty:
                st.metric("🏏 Highest Run Scorer", f"{top_scorer.index[0]}", f"{top_scorer.values[0]:,.0f} runs")

    with col2:
        if ball is not None and 'bowler' in ball.columns and 'is_wicket' in ball.columns:
            top_wicket_taker = ball[ball['is_wicket'] == True].groupby('bowler').size().sort_values(
                ascending=False).head(1)
            if not top_wicket_taker.empty:
                st.metric("🎯 Highest Wicket Taker", f"{top_wicket_taker.index[0]}",
                          f"{top_wicket_taker.values[0]} wickets")

else:
    st.markdown("""
    <div class="warning-box">
    ⚠️ **Data Loading Issues**

    Please check that the following files exist in the 'data/' directory:
    - ball_by_ball_data.csv
    - ipl_matches_data.csv
    - players-data-updated.csv
    - teams_data.csv

    The files should be in the correct format with proper headers.
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    IPL Analysis | Data from 2008-2025 | Built with Streamlit | 📊 Advanced Analytics | 🔮 ML Predictions
</div>
""", unsafe_allow_html=True)