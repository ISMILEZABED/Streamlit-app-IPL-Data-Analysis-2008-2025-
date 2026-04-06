import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data, get_player_stats, get_available_players
from utils.helper import calculate_strike_rate

st.set_page_config(page_title="Player Profile", page_icon="👤", layout="wide")

# Load data
ball, matches, players, teams = load_data()

st.title("👤 Player Profile")
st.markdown("### Comprehensive player profile and career statistics")

if ball is not None:
    # Get all players
    all_players = get_available_players(ball)

    if all_players:
        selected_player = st.selectbox("Select Player", all_players)

        # Get player info
        player_info = players[players[
                                  'player_name'] == selected_player] if players is not None and 'player_name' in players.columns else pd.DataFrame()

        # Display player header
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown(f"## {selected_player}")

            if not player_info.empty:
                col1a, col2a = st.columns(2)
                with col1a:
                    if 'bat_style' in player_info.columns:
                        st.markdown(f"**Batting Style:** {player_info['bat_style'].iloc[0]}")
                    if 'bowl_style' in player_info.columns:
                        st.markdown(f"**Bowling Style:** {player_info['bowl_style'].iloc[0]}")
                with col2a:
                    if 'field_pos' in player_info.columns and pd.notna(player_info['field_pos'].iloc[0]):
                        st.markdown(f"**Fielding Position:** {player_info['field_pos'].iloc[0]}")

        with col2:
            if not player_info.empty and 'player_image' in player_info.columns:
                image_url = player_info['player_image'].iloc[0]
                if pd.notna(image_url) and image_url != '':
                    st.image(image_url, width=150)

        st.markdown("---")

        # Get batting and bowling data
        batting_data = ball[ball['batsman'] == selected_player] if 'batsman' in ball.columns else pd.DataFrame()
        bowling_data = ball[ball['bowler'] == selected_player] if 'bowler' in ball.columns else pd.DataFrame()

        # Tabs for different aspects
        tab1, tab2, tab3 = st.tabs(["🏏 Batting Career", "🎯 Bowling Career", "📊 Career Timeline"])

        with tab1:
            if len(batting_data) > 0:
                st.subheader("Batting Statistics")

                # Calculate batting stats
                runs = batting_data['runs_batsman'].sum()
                balls = len(batting_data)
                strike_rate = (runs / balls * 100) if balls > 0 else 0
                fours = batting_data[batting_data['runs_batsman'] == 4].shape[0]
                sixes = batting_data[batting_data['runs_batsman'] == 6].shape[0]

                dismissals = batting_data[batting_data['is_wicket'] == True].shape[
                    0] if 'is_wicket' in batting_data.columns else 0
                average = (runs / dismissals) if dismissals > 0 else runs

                matches_played = len(batting_data['match_id'].unique()) if 'match_id' in batting_data.columns else 0

                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Runs", f"{runs:,}")
                with col2:
                    st.metric("Strike Rate", f"{strike_rate:.2f}")
                with col3:
                    st.metric("Average", f"{average:.2f}")
                with col4:
                    st.metric("Matches", matches_played)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Fours", fours)
                with col2:
                    st.metric("Sixes", sixes)
                with col3:
                    st.metric("Balls Faced", balls)

                st.markdown("---")

                # Season-wise batting performance
                if 'season' in batting_data.columns:
                    st.subheader("Season-wise Batting Performance")

                    season_batting = batting_data.groupby('season').agg({
                        'runs_batsman': 'sum',
                        'ball': 'count'
                    }).reset_index()
                    season_batting.columns = ['Season', 'Runs', 'Balls']
                    season_batting['Strike Rate'] = (season_batting['Runs'] / season_batting['Balls'] * 100).round(2)

                    if not season_batting.empty:
                        col1, col2 = st.columns(2)
                        with col1:
                            fig = px.line(season_batting, x='Season', y='Runs',
                                          title='Runs by Season', markers=True)
                            fig.update_layout(height=400)
                            st.plotly_chart(fig, use_container_width=True)

                        with col2:
                            fig = px.line(season_batting, x='Season', y='Strike Rate',
                                          title='Strike Rate by Season', markers=True)
                            fig.update_layout(height=400)
                            st.plotly_chart(fig, use_container_width=True)

                        with st.expander("View Season-wise Details"):
                            st.dataframe(season_batting)

                # Run distribution
                st.subheader("Run Distribution")
                run_dist = batting_data['runs_batsman'].value_counts().sort_index()
                if not run_dist.empty:
                    fig = px.bar(x=run_dist.index, y=run_dist.values,
                                 title=f'Run Distribution for {selected_player}',
                                 labels={'x': 'Runs per Ball', 'y': 'Frequency'})
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

                # Opposition analysis
                if 'team_bowling' in batting_data.columns:
                    st.subheader("Performance Against Teams")

                    opposition_stats = batting_data.groupby('team_bowling').agg({
                        'runs_batsman': 'sum',
                        'ball': 'count'
                    }).reset_index()
                    opposition_stats.columns = ['Opposition', 'Runs', 'Balls']
                    opposition_stats['Strike Rate'] = (
                                opposition_stats['Runs'] / opposition_stats['Balls'] * 100).round(2)
                    opposition_stats = opposition_stats.sort_values('Runs', ascending=False)

                    if not opposition_stats.empty:
                        fig = px.bar(opposition_stats.head(10), x='Opposition', y='Runs',
                                     title=f'Top 10 Teams by Runs Scored',
                                     color='Strike Rate', color_continuous_scale='Viridis')
                        fig.update_layout(height=450)
                        st.plotly_chart(fig, use_container_width=True)

                        with st.expander("View Opposition-wise Details"):
                            st.dataframe(opposition_stats)

            else:
                st.info(f"No batting data available for {selected_player}")

        with tab2:
            if len(bowling_data) > 0:
                st.subheader("Bowling Statistics")

                # Calculate bowling stats
                wickets = bowling_data[bowling_data['is_wicket'] == True].shape[
                    0] if 'is_wicket' in bowling_data.columns else 0
                runs_conceded = bowling_data['runs_batsman'].sum()
                balls_bowled = len(bowling_data)
                economy = (runs_conceded / (balls_bowled / 6)) if balls_bowled > 0 else 0

                matches_bowled = len(bowling_data['match_id'].unique()) if 'match_id' in bowling_data.columns else 0
                average = runs_conceded / wickets if wickets > 0 else runs_conceded
                strike_rate = balls_bowled / wickets if wickets > 0 else 0

                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Wickets", f"{wickets:,}")
                with col2:
                    st.metric("Economy", f"{economy:.2f}")
                with col3:
                    st.metric("Average", f"{average:.2f}")
                with col4:
                    st.metric("Matches", matches_bowled)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Runs Conceded", f"{runs_conceded:,}")
                with col2:
                    st.metric("Balls Bowled", balls_bowled)
                with col3:
                    st.metric("Strike Rate", f"{strike_rate:.2f}")

                st.markdown("---")

                # Season-wise bowling performance
                if 'season' in bowling_data.columns:
                    st.subheader("Season-wise Bowling Performance")

                    season_bowling = bowling_data.groupby('season').agg({
                        'runs_batsman': 'sum',
                        'ball': 'count',
                        'is_wicket': 'sum' if 'is_wicket' in bowling_data.columns else lambda x: 0
                    }).reset_index()
                    season_bowling.columns = ['Season', 'Runs', 'Balls', 'Wickets']
                    season_bowling['Economy'] = (season_bowling['Runs'] / (season_bowling['Balls'] / 6)).round(2)

                    if not season_bowling.empty:
                        col1, col2 = st.columns(2)
                        with col1:
                            fig = px.line(season_bowling, x='Season', y='Wickets',
                                          title='Wickets by Season', markers=True)
                            fig.update_layout(height=400)
                            st.plotly_chart(fig, use_container_width=True)

                        with col2:
                            fig = px.line(season_bowling, x='Season', y='Economy',
                                          title='Economy Rate by Season', markers=True)
                            fig.update_layout(height=400)
                            st.plotly_chart(fig, use_container_width=True)

                        with st.expander("View Season-wise Details"):
                            st.dataframe(season_bowling)

                # Wicket distribution by type
                if 'wicket_kind' in bowling_data.columns:
                    st.subheader("Wicket Distribution")
                    wicket_types = bowling_data[bowling_data['is_wicket'] == True][
                        'wicket_kind'].value_counts().reset_index()
                    if not wicket_types.empty:
                        wicket_types.columns = ['Dismissal Type', 'Count']
                        fig = px.pie(wicket_types, values='Count', names='Dismissal Type',
                                     title=f'Wicket Types for {selected_player}')
                        st.plotly_chart(fig, use_container_width=True)

                # Opposition analysis
                if 'team_batting' in bowling_data.columns:
                    st.subheader("Performance Against Teams")

                    opposition_bowling = bowling_data.groupby('team_batting').agg({
                        'runs_batsman': 'sum',
                        'ball': 'count',
                        'is_wicket': 'sum' if 'is_wicket' in bowling_data.columns else lambda x: 0
                    }).reset_index()
                    opposition_bowling.columns = ['Opposition', 'Runs', 'Balls', 'Wickets']
                    opposition_bowling['Economy'] = (
                                opposition_bowling['Runs'] / (opposition_bowling['Balls'] / 6)).round(2)
                    opposition_bowling = opposition_bowling.sort_values('Wickets', ascending=False)

                    if not opposition_bowling.empty:
                        fig = px.bar(opposition_bowling.head(10), x='Opposition', y='Wickets',
                                     title=f'Top 10 Teams by Wickets Taken',
                                     color='Economy', color_continuous_scale='Reds')
                        fig.update_layout(height=450)
                        st.plotly_chart(fig, use_container_width=True)

                        with st.expander("View Opposition-wise Details"):
                            st.dataframe(opposition_bowling)

            else:
                st.info(f"No bowling data available for {selected_player}")

        with tab3:
            st.subheader("Career Timeline")

            if 'season' in ball.columns:
                # Combine batting and bowling data
                batting_seasons = batting_data.groupby('season').agg({
                    'runs_batsman': 'sum',
                    'match_id': 'nunique'
                }).reset_index() if len(batting_data) > 0 else pd.DataFrame()

                bowling_seasons = bowling_data.groupby('season').agg({
                    'runs_batsman': 'sum',
                    'is_wicket': 'sum' if 'is_wicket' in bowling_data.columns else lambda x: 0,
                    'match_id': 'nunique'
                }).reset_index() if len(bowling_data) > 0 else pd.DataFrame()

                if not batting_seasons.empty or not bowling_seasons.empty:
                    col1, col2 = st.columns(2)

                    with col1:
                        if not batting_seasons.empty:
                            batting_seasons.columns = ['Season', 'Runs', 'Matches']
                            fig = px.bar(batting_seasons, x='Season', y='Runs',
                                         title=f'Runs per Season - {selected_player}',
                                         color='Runs', color_continuous_scale='Greens')
                            fig.update_layout(height=400)
                            st.plotly_chart(fig, use_container_width=True)

                    with col2:
                        if not bowling_seasons.empty:
                            bowling_seasons.columns = ['Season', 'Runs', 'Wickets', 'Matches']
                            fig = px.bar(bowling_seasons, x='Season', y='Wickets',
                                         title=f'Wickets per Season - {selected_player}',
                                         color='Wickets', color_continuous_scale='Reds')
                            fig.update_layout(height=400)
                            st.plotly_chart(fig, use_container_width=True)

                    # Combined career progression
                    st.subheader("Career Progression")

                    if not batting_seasons.empty:
                        fig = px.line(batting_seasons, x='Season', y='Runs',
                                      title=f'Batting Career Progression',
                                      markers=True)
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)

            # Milestones
            st.subheader("🏆 Career Milestones")

            col1, col2 = st.columns(2)

            with col1:
                if len(batting_data) > 0 and 'match_id' in batting_data.columns:
                    match_scores = batting_data.groupby('match_id')['runs_batsman'].sum().sort_values(ascending=False)
                    if not match_scores.empty:
                        highest_score = match_scores.iloc[0]
                        st.metric("Highest Score", f"{highest_score:.0f}")

                    fifty_plus = len(match_scores[match_scores >= 50])
                    st.metric("50+ Scores", fifty_plus)

                    hundred_plus = len(match_scores[match_scores >= 100])
                    st.metric("100+ Scores", hundred_plus)

            with col2:
                if len(bowling_data) > 0 and 'is_wicket' in bowling_data.columns and 'match_id' in bowling_data.columns:
                    match_wickets = bowling_data[bowling_data['is_wicket'] == True].groupby(
                        'match_id').size().sort_values(ascending=False)
                    if not match_wickets.empty:
                        best_figures = match_wickets.iloc[0]
                        st.metric("Best Bowling", f"{best_figures:.0f} wickets")

                    three_plus = len(match_wickets[match_wickets >= 3])
                    st.metric("3+ Wicket Hauls", three_plus)

                    five_plus = len(match_wickets[match_wickets >= 5])
                    st.metric("5+ Wicket Hauls", five_plus)

    else:
        st.info("No player data available. Please check the ball-by-ball data file.")
else:
    st.error("Unable to load ball-by-ball data. Please check the data file.")