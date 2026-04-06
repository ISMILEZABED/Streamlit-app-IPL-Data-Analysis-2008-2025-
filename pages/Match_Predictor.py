import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from utils.data_loader import load_data, get_available_teams

st.set_page_config(page_title="Match Predictor", page_icon="🔮", layout="wide")

st.title("🔮 IPL Match Predictor")
st.markdown("### Machine Learning based match outcome prediction")

# Define helper functions FIRST
def calculate_team_metrics(matches, team):
    """Calculate team metrics for prediction"""
    team_matches = matches[(matches['team1'] == team) | (matches['team2'] == team)]

    if len(team_matches) == 0:
        return {'win_percentage': 0, 'recent_form': 0}

    wins = team_matches[team_matches['winner'] == team].shape[0] if 'winner' in team_matches.columns else 0
    win_percentage = (wins / len(team_matches)) * 100

    # Calculate recent form (last 5 matches)
    recent_form = 0
    if 'match_date' in team_matches.columns:
        recent_matches = team_matches.sort_values('match_date', ascending=False).head(5)
        recent_wins = recent_matches[recent_matches['winner'] == team].shape[
            0] if 'winner' in recent_matches.columns else 0
        recent_form = recent_wins
    else:
        recent_form = wins / max(1, len(team_matches)) * 5

    return {
        'win_percentage': win_percentage,
        'recent_form': recent_form
    }


def calculate_venue_metrics(matches, venue, team1, team2):
    """Calculate venue-specific statistics"""
    venue_matches = matches[matches['city'] == venue] if 'city' in matches.columns else pd.DataFrame()

    team1_wins = 0
    team2_wins = 0

    if not venue_matches.empty and 'winner' in venue_matches.columns:
        team1_wins = venue_matches[
            ((venue_matches['team1'] == team1) | (venue_matches['team2'] == team1)) &
            (venue_matches['winner'] == team1)
            ].shape[0]

        team2_wins = venue_matches[
            ((venue_matches['team1'] == team2) | (venue_matches['team2'] == team2)) &
            (venue_matches['winner'] == team2)
            ].shape[0]

    return {
        'team1_wins': max(team1_wins, 1),
        'team2_wins': max(team2_wins, 1)
    }


def calculate_head_to_head(matches, team1, team2):
    """Calculate head-to-head record"""
    h2h_matches = matches[
        ((matches['team1'] == team1) & (matches['team2'] == team2)) |
        ((matches['team1'] == team2) & (matches['team2'] == team1))
        ]

    team1_wins = 0
    team2_wins = 0

    if not h2h_matches.empty and 'winner' in h2h_matches.columns:
        team1_wins = h2h_matches[h2h_matches['winner'] == team1].shape[0]
        team2_wins = h2h_matches[h2h_matches['winner'] == team2].shape[0]

    return {
        'team1_wins': max(team1_wins, 1),
        'team2_wins': max(team2_wins, 1)
    }


# Load data
ball, matches, players, teams = load_data()

if matches is not None:
    st.markdown("""
    ### How it works
    This predictor uses historical IPL data to predict match outcomes based on:
    - Team performance history
    - Venue statistics
    - Head-to-head records
    - Recent form
    """)

    col1, col2 = st.columns(2)

    with col1:
        team1 = st.selectbox("Select Team 1", get_available_teams(matches))
    with col2:
        team2 = st.selectbox("Select Team 2", [t for t in get_available_teams(matches) if t != team1])

    # Venue selection
    venues = matches['city'].dropna().unique() if 'city' in matches.columns else []
    venue = st.selectbox("Select Venue", sorted(venues)) if len(venues) > 0 else "Neutral"

    if st.button("Predict Match Outcome", type="primary"):
        with st.spinner("Analyzing data and making prediction..."):
            # Calculate team statistics
            team1_stats = calculate_team_metrics(matches, team1)
            team2_stats = calculate_team_metrics(matches, team2)
            venue_stats = calculate_venue_metrics(matches, venue, team1, team2)
            head_to_head = calculate_head_to_head(matches, team1, team2)

            # Display analysis
            st.markdown("---")
            st.subheader("📊 Analysis")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown(f"**{team1}**")
                st.metric("Win %", f"{team1_stats['win_percentage']:.1f}%")
                st.metric("Recent Form", f"{team1_stats['recent_form']}/5")

            with col2:
                st.markdown(f"**{team2}**")
                st.metric("Win %", f"{team2_stats['win_percentage']:.1f}%")
                st.metric("Recent Form", f"{team2_stats['recent_form']}/5")

            with col3:
                st.markdown(f"**At {venue}**")
                st.metric(f"{team1} Wins", venue_stats['team1_wins'])
                st.metric(f"{team2} Wins", venue_stats['team2_wins'])

            # Head-to-head
            st.markdown("---")
            st.subheader("🤝 Head-to-Head Record")
            h2h_df = pd.DataFrame({
                'Team': [team1, team2],
                'Wins': [head_to_head['team1_wins'], head_to_head['team2_wins']]
            })
            fig = px.bar(h2h_df, x='Team', y='Wins',
                         title=f'{team1} vs {team2} - All Time',
                         color='Wins', color_continuous_scale='Viridis')
            st.plotly_chart(fig, use_container_width=True)

            # Prediction
            st.markdown("---")
            st.subheader("🎯 Prediction")

            # Simple weighted scoring system
            team1_score = (
                    team1_stats['win_percentage'] * 0.3 +
                    head_to_head['team1_wins'] / (head_to_head['team1_wins'] + head_to_head['team2_wins']) * 0.3 +
                    venue_stats['team1_wins'] / (venue_stats['team1_wins'] + venue_stats['team2_wins']) * 0.2 +
                    team1_stats['recent_form'] / 5 * 0.2
            )

            team2_score = (
                    team2_stats['win_percentage'] * 0.3 +
                    head_to_head['team2_wins'] / (head_to_head['team1_wins'] + head_to_head['team2_wins']) * 0.3 +
                    venue_stats['team2_wins'] / (venue_stats['team1_wins'] + venue_stats['team2_wins']) * 0.2 +
                    team2_stats['recent_form'] / 5 * 0.2
            )

            total = team1_score + team2_score
            team1_prob = (team1_score / total) * 100
            team2_prob = (team2_score / total) * 100

            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"### {team1}")
                st.progress(team1_prob / 100)
                st.markdown(f"### {team1_prob:.1f}% Chance")

            with col2:
                st.markdown(f"### {team2}")
                st.progress(team2_prob / 100)
                st.markdown(f"### {team2_prob:.1f}% Chance")

            predicted_winner = team1 if team1_prob > team2_prob else team2
            st.success(f"🔮 Predicted Winner: **{predicted_winner}**")

            st.info("""
            **Note:** This prediction is based on historical data and statistical analysis.
            Real match outcomes depend on many factors including player form, pitch conditions,
            and team composition on match day.
            """)
else:
    st.error("Unable to load matches data. Please check the data files.")