import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data
from utils.helper import calculate_run_rate_progression

st.set_page_config(page_title="Season Analysis", page_icon="📅", layout="wide")

# Load data
ball, matches, players, teams = load_data()

st.title("📅 Season-wise Analysis")
st.markdown("### Deep dive into IPL seasons and trends")

if matches is not None and ball is not None:
    # Season selector
    available_seasons = sorted(matches['season'].dropna().unique())
    selected_season = st.selectbox("Select Season", available_seasons)

    # Filter data for selected season
    season_matches = matches[matches['season'] == selected_season]
    season_ball = ball[ball['season'] == selected_season] if 'season' in ball.columns else pd.DataFrame()

    # Season Overview
    st.markdown(f"### Season {selected_season} Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        matches_count = len(season_matches)
        st.metric("Total Matches", matches_count)

    with col2:
        if not season_ball.empty:
            total_runs = season_ball['runs_batsman'].sum()
            st.metric("Total Runs", f"{total_runs:,}")

    with col3:
        if not season_ball.empty and 'is_wicket' in season_ball.columns:
            total_wickets = season_ball[season_ball['is_wicket'] == True].shape[0]
            st.metric("Total Wickets", total_wickets)

    with col4:
        if not season_ball.empty and 'runs_batsman' in season_ball.columns:
            avg_runs_per_match = total_runs / matches_count if matches_count > 0 else 0
            st.metric("Avg Runs/Match", f"{avg_runs_per_match:.1f}")

    st.markdown("---")

    # Team Performance in Season
    st.subheader("🏆 Team Performance")

    if 'winner' in season_matches.columns:
        team_wins = season_matches['winner'].value_counts().reset_index()
        team_wins.columns = ['Team', 'Wins']

        fig = px.bar(team_wins, x='Team', y='Wins',
                     title=f'Team Wins in IPL {selected_season}',
                     color='Wins', color_continuous_scale='Viridis')
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)

    # Run Rate Progression
    st.subheader("📈 Run Rate Progression")

    if not season_ball.empty:
        over_runs = season_ball.groupby('over')['runs_batsman'].mean().reset_index()
        over_runs.columns = ['Over', 'Avg Runs']

        fig = px.line(over_runs, x='Over', y='Avg Runs',
                      title=f'Average Runs per Over in IPL {selected_season}',
                      markers=True)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

        # Cumulative runs
        over_runs['Cumulative Runs'] = over_runs['Avg Runs'].cumsum()
        fig2 = px.line(over_runs, x='Over', y='Cumulative Runs',
                       title=f'Cumulative Runs by Over in IPL {selected_season}',
                       markers=True)
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)

    # Top Performers
    st.subheader("🏅 Top Performers")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Top Run Scorers")
        if not season_ball.empty and 'batsman' in season_ball.columns:
            top_batsmen = season_ball.groupby('batsman')['runs_batsman'].sum().sort_values(ascending=False).head(
                10).reset_index()
            top_batsmen.columns = ['Batsman', 'Runs']

            fig = px.bar(top_batsmen, x='Batsman', y='Runs',
                         title=f'Top 10 Run Scorers in IPL {selected_season}',
                         color='Runs', color_continuous_scale='Greens')
            fig.update_layout(height=450)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### Top Wicket Takers")
        if not season_ball.empty and 'bowler' in season_ball.columns and 'is_wicket' in season_ball.columns:
            top_bowlers = season_ball[season_ball['is_wicket'] == True].groupby('bowler').size().sort_values(
                ascending=False).head(10).reset_index(name='Wickets')

            fig = px.bar(top_bowlers, x='bowler', y='Wickets',
                         title=f'Top 10 Wicket Takers in IPL {selected_season}',
                         color='Wickets', color_continuous_scale='Reds')
            fig.update_layout(height=450)
            st.plotly_chart(fig, use_container_width=True)

    # Boundary Analysis
    st.subheader("🎯 Boundary Analysis")

    if not season_ball.empty and 'runs_batsman' in season_ball.columns:
        col1, col2 = st.columns(2)

        with col1:
            boundaries = season_ball[season_ball['runs_batsman'].isin([4, 6])][
                'runs_batsman'].value_counts().reset_index()
            boundaries.columns = ['Runs', 'Count']

            fig = px.pie(boundaries, values='Count', names='Runs',
                         title=f'Four vs Six Distribution in IPL {selected_season}',
                         color_discrete_sequence=['#0066CC', '#FF4B4B'])
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Four and six per match
            if 'match_id' in season_ball.columns:
                boundaries_per_match = season_ball[season_ball['runs_batsman'].isin([4, 6])].groupby(
                    ['match_id', 'runs_batsman']).size().unstack(fill_value=0).reset_index()
                boundaries_per_match.columns = ['match_id', 'Fours', 'Sixes']

                avg_fours = boundaries_per_match['Fours'].mean()
                avg_sixes = boundaries_per_match['Sixes'].mean()

                st.metric("Average Fours per Match", f"{avg_fours:.1f}")
                st.metric("Average Sixes per Match", f"{avg_sixes:.1f}")

    # Match Results Distribution
    st.subheader("📊 Match Results")

    col1, col2 = st.columns(2)

    with col1:
        if 'win_by_runs' in season_matches.columns:
            runs_wins = season_matches[season_matches['win_by_runs'].notna() & (season_matches['win_by_runs'] > 0)]
            if not runs_wins.empty:
                fig = px.histogram(runs_wins, x='win_by_runs', nbins=20,
                                   title=f'Distribution of Wins by Runs in IPL {selected_season}')
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)

    with col2:
        if 'win_by_wickets' in season_matches.columns:
            wickets_wins = season_matches[
                season_matches['win_by_wickets'].notna() & (season_matches['win_by_wickets'] > 0)]
            if not wickets_wins.empty:
                fig = px.histogram(wickets_wins, x='win_by_wickets', nbins=10,
                                   title=f'Distribution of Wins by Wickets in IPL {selected_season}')
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)

    # Toss Analysis for the Season
    st.subheader("🎲 Toss Analysis")

    if 'toss_winner' in season_matches.columns and 'toss_decision' in season_matches.columns:
        col1, col2 = st.columns(2)

        with col1:
            toss_wins = season_matches['toss_winner'].value_counts().head(10).reset_index()
            toss_wins.columns = ['Team', 'Toss Wins']
            fig = px.bar(toss_wins, x='Team', y='Toss Wins',
                         title=f'Most Toss Wins in IPL {selected_season}',
                         color='Toss Wins')
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            toss_decisions = season_matches['toss_decision'].value_counts().reset_index()
            toss_decisions.columns = ['Decision', 'Count']
            fig = px.pie(toss_decisions, values='Count', names='Decision',
                         title=f'Toss Decisions in IPL {selected_season}')
            st.plotly_chart(fig, use_container_width=True)

        # Win percentage after toss decision
        st.subheader("Win Percentage by Toss Decision")

        bat_first = season_matches[season_matches['toss_decision'] == 'bat']
        field_first = season_matches[season_matches['toss_decision'] == 'field']

        col1a, col2a = st.columns(2)

        with col1a:
            if not bat_first.empty:
                bat_wins = bat_first[bat_first['winner'] == bat_first['toss_winner']].shape[0]
                bat_pct = (bat_wins / len(bat_first) * 100) if len(bat_first) > 0 else 0
                st.metric("Win % when Batting First", f"{bat_pct:.1f}%")

        with col2a:
            if not field_first.empty:
                field_wins = field_first[field_first['winner'] == field_first['toss_winner']].shape[0]
                field_pct = (field_wins / len(field_first) * 100) if len(field_first) > 0 else 0
                st.metric("Win % when Fielding First", f"{field_pct:.1f}%")

    # Venue Analysis
    st.subheader("🏟️ Venue Analysis")

    if 'city' in season_matches.columns:
        venue_stats = season_matches.groupby('city').agg({
            'winner': 'count',
            'match_id': 'count'
        }).reset_index()
        venue_stats.columns = ['Venue', 'Matches', 'Total']
        venue_stats = venue_stats.sort_values('Matches', ascending=False).head(10)

        fig = px.bar(venue_stats, x='Venue', y='Matches',
                     title=f'Most Used Venues in IPL {selected_season}',
                     color='Matches')
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

else:
    st.error("Unable to load data. Please check the data files.")