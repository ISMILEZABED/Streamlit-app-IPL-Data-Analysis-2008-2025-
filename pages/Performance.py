import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data, get_available_teams
from utils.helper import get_top_batsmen, get_top_bowlers

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

# Load data
ball, matches, players, teams = load_data()

st.title("📊 IPL Analytics Performance")
st.markdown("### Key Performance Indicators and Trends")

if ball is not None and matches is not None:
    # KPIs Row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_matches = matches.shape[0]
        st.metric("Total Matches", f"{total_matches:,}", delta="2008-2025")

    with col2:
        total_runs = ball['runs_batsman'].sum() if 'runs_batsman' in ball.columns else 0
        st.metric("Total Runs", f"{total_runs:,}")

    with col3:
        total_fours = ball[ball['runs_batsman'] == 4].shape[0] if 'runs_batsman' in ball.columns else 0
        st.metric("Total Fours", f"{total_fours:,}")

    with col4:
        total_sixes = ball[ball['runs_batsman'] == 6].shape[0] if 'runs_batsman' in ball.columns else 0
        st.metric("Total Sixes", f"{total_sixes:,}")

    st.markdown("---")

    # Season-wise Trends
    st.subheader("📈 Season-wise Trends")

    col1, col2 = st.columns(2)

    with col1:
        if 'season' in ball.columns and 'runs_batsman' in ball.columns:
            season_runs = ball.groupby('season')['runs_batsman'].sum().reset_index()
            fig = px.line(season_runs, x='season', y='runs_batsman',
                          title='Total Runs by Season', markers=True)
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Season data not available for runs analysis")

    with col2:
        if 'season' in ball.columns and 'is_wicket' in ball.columns:
            season_wickets = ball[ball['is_wicket'] == True].groupby('season').size().reset_index(name='wickets')
            fig = px.line(season_wickets, x='season', y='wickets',
                          title='Total Wickets by Season', markers=True)
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Season data not available for wickets analysis")

    # Top Players
    st.markdown("---")
    st.subheader("🏆 Top Players")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Top Run Scorers")
        top_batsmen = get_top_batsmen(ball, min_balls=100, limit=10)
        if not top_batsmen.empty:
            fig = px.bar(top_batsmen, x='batsman', y='runs',
                         title='Top 10 Run Scorers',
                         color='runs', color_continuous_scale='Viridis')
            fig.update_layout(height=450)
            st.plotly_chart(fig, use_container_width=True)

            with st.expander("View Detailed Stats"):
                st.dataframe(top_batsmen.style.format({
                    'runs': '{:,.0f}',
                    'strike_rate': '{:.2f}',
                    'average': '{:.2f}'
                }))
        else:
            st.info("No batting data available")

    with col2:
        st.markdown("#### Top Wicket Takers")
        top_bowlers = get_top_bowlers(ball, min_balls=60, limit=10)
        if not top_bowlers.empty:
            fig = px.bar(top_bowlers, x='bowler', y='wickets',
                         title='Top 10 Wicket Takers',
                         color='wickets', color_continuous_scale='Reds')
            fig.update_layout(height=450)
            st.plotly_chart(fig, use_container_width=True)

            with st.expander("View Detailed Stats"):
                st.dataframe(top_bowlers.style.format({
                    'runs_conceded': '{:,.0f}',
                    'economy': '{:.2f}',
                    'average': '{:.2f}'
                }))
        else:
            st.info("No bowling data available")

    # Team Performance
    st.markdown("---")
    st.subheader("🏆 Team Performance Analysis")

    if 'team1' in matches.columns and 'winner' in matches.columns:
        try:
            # Get all teams
            all_teams = pd.concat([matches['team1'], matches['team2']]).dropna().unique()

            # Calculate wins and matches for each team
            team_stats_data = []
            for team in all_teams:
                matches_played = ((matches['team1'] == team) | (matches['team2'] == team)).sum()
                wins = matches[matches['winner'] == team].shape[0]
                win_percentage = (wins / matches_played * 100) if matches_played > 0 else 0

                team_stats_data.append({
                    'Team': team,
                    'Matches': matches_played,
                    'Wins': wins,
                    'Win %': round(win_percentage, 1)
                })

            team_stats = pd.DataFrame(team_stats_data).sort_values('Wins', ascending=False).head(8)

            fig = px.bar(team_stats, x='Team', y='Wins',
                         title='Most Successful Teams (by Wins)',
                         color='Win %', color_continuous_scale='Greens')
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)

            st.dataframe(team_stats.style.format({
                'Wins': '{:.0f}',
                'Win %': '{:.1f}%'
            }))
        except Exception as e:
            st.warning(f"Team performance data incomplete: {e}")
    else:
        st.info("Team performance data not available")

    # Boundary Analysis
    st.markdown("---")
    st.subheader("🎯 Boundary Analysis")

    if 'runs_batsman' in ball.columns:
        col1, col2 = st.columns(2)

        with col1:
            boundary_counts = ball[ball['runs_batsman'].isin([4, 6])]['runs_batsman'].value_counts().reset_index()
            if not boundary_counts.empty:
                boundary_counts.columns = ['Runs', 'Count']
                fig = px.pie(boundary_counts, values='Count', names='Runs',
                             title='Four vs Six Distribution',
                             color_discrete_sequence=['#0066CC', '#FF4B4B'])
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            if 'season' in ball.columns:
                boundaries_by_season = ball[ball['runs_batsman'].isin([4, 6])].groupby(
                    ['season', 'runs_batsman']).size().reset_index(name='count')
                if not boundaries_by_season.empty:
                    fig = px.bar(boundaries_by_season, x='season', y='count', color='runs_batsman',
                                 title='Boundaries by Season', barmode='group')
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

    # Run Rate Analysis
    st.markdown("---")
    st.subheader("⚡ Run Rate Analysis")

    if 'over' in ball.columns and 'runs_batsman' in ball.columns:
        over_avg_runs = ball.groupby('over')['runs_batsman'].mean().reset_index()
        over_avg_runs.columns = ['Over', 'Average Runs']

        fig = px.bar(over_avg_runs, x='Over', y='Average Runs',
                     title='Average Runs per Over Across All Seasons',
                     color='Average Runs', color_continuous_scale='Blues')
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Run rate analysis requires 'over' column in data")

else:
    st.error("Unable to load data. Please check the data files in the 'data/' directory.")