import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data, get_available_batsmen
from utils.helper import calculate_strike_rate, get_player_head_to_head, get_available_bowlers

st.set_page_config(page_title="Batter Analysis", page_icon="🏏", layout="wide")

# Load data
ball, matches, players, teams = load_data()

st.title("🏏 Batter Performance Analysis")
st.markdown("### In-depth batting statistics and performance metrics")

if ball is not None:
    # Get unique batsmen
    batsmen = get_available_batsmen(ball)

    if batsmen:
        col1, col2 = st.columns([2, 1])

        with col1:
            selected_batsman = st.selectbox("Select Batsman", batsmen, key="batsman_select")

        with col2:
            if players is not None and 'player_name' in players.columns:
                player_info = players[players['player_name'] == selected_batsman]
                if not player_info.empty:
                    bat_style = player_info['bat_style'].iloc[0] if 'bat_style' in player_info.columns else 'N/A'
                    st.info(f"**Batting Style:** {bat_style}")

        # Filter data for selected batsman
        batsman_data = ball[ball['batsman'] == selected_batsman]

        if len(batsman_data) > 0:
            # Calculate basic stats
            runs = batsman_data['runs_batsman'].sum()
            balls_faced = len(batsman_data)
            strike_rate = calculate_strike_rate(runs, balls_faced)
            fours = batsman_data[batsman_data['runs_batsman'] == 4].shape[0]
            sixes = batsman_data[batsman_data['runs_batsman'] == 6].shape[0]
            boundaries = fours + sixes
            dot_balls = batsman_data[batsman_data['runs_batsman'] == 0].shape[0]

            dismissals = batsman_data[batsman_data['is_wicket'] == True].shape[
                0] if 'is_wicket' in batsman_data.columns else 0
            average = (runs / dismissals) if dismissals > 0 else runs

            # Display key metrics
            st.markdown("### 📊 Key Batting Metrics")
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.metric("Total Runs", f"{runs:,}")
            with col2:
                st.metric("Balls Faced", f"{balls_faced:,}")
            with col3:
                st.metric("Strike Rate", f"{strike_rate:.2f}")
            with col4:
                st.metric("Average", f"{average:.2f}")
            with col5:
                st.metric("Boundaries", boundaries)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Fours", fours)
            with col2:
                st.metric("Sixes", sixes)
            with col3:
                st.metric("Dot Balls", dot_balls)
            with col4:
                st.metric("Dismissals", dismissals)

            st.markdown("---")

            # Performance Charts
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Run Distribution")
                run_dist = batsman_data['runs_batsman'].value_counts().sort_index()
                if not run_dist.empty:
                    fig = px.bar(x=run_dist.index, y=run_dist.values,
                                 title=f"Run Distribution for {selected_batsman}",
                                 labels={'x': 'Runs per Ball', 'y': 'Frequency'})
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

            with col2:
                st.subheader("Boundary Analysis")
                boundary_data = pd.DataFrame({
                    'Type': ['Fours', 'Sixes'],
                    'Count': [fours, sixes]
                })
                if boundary_data['Count'].sum() > 0:
                    fig = px.pie(boundary_data, values='Count', names='Type',
                                 title=f"Boundary Distribution for {selected_batsman}",
                                 color_discrete_sequence=['#0066CC', '#FF4B4B'])
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No boundaries recorded")

            # Season-wise Performance
            st.subheader("📈 Season-wise Performance")
            if 'season' in batsman_data.columns:
                season_stats = batsman_data.groupby('season').agg({
                    'runs_batsman': 'sum',
                    'ball': 'count'
                }).reset_index()
                season_stats.columns = ['Season', 'Runs', 'Balls']
                season_stats['Strike Rate'] = (season_stats['Runs'] / season_stats['Balls'] * 100).round(2)

                if not season_stats.empty:
                    fig = px.line(season_stats, x='Season', y='Runs',
                                  title=f'Runs by Season for {selected_batsman}',
                                  markers=True)
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

                    with st.expander("View Season-wise Stats"):
                        st.dataframe(season_stats)

            # Dismissal Analysis
            st.subheader("🎯 Dismissal Analysis")
            if 'wicket_kind' in batsman_data.columns:
                dismissals_data = batsman_data[batsman_data['is_wicket'] == True][
                    'wicket_kind'].value_counts().reset_index()
                if not dismissals_data.empty:
                    dismissals_data.columns = ['Dismissal Type', 'Count']

                    col1, col2 = st.columns([1, 1])
                    with col1:
                        fig = px.pie(dismissals_data, values='Count', names='Dismissal Type',
                                     title=f'Dismissal Types for {selected_batsman}')
                        st.plotly_chart(fig, use_container_width=True)

                    with col2:
                        # Bowler-wise dismissals
                        bowler_dismissals = batsman_data[batsman_data['is_wicket'] == True][
                            'bowler'].value_counts().head(10).reset_index()
                        if not bowler_dismissals.empty:
                            bowler_dismissals.columns = ['Bowler', 'Dismissals']
                            fig = px.bar(bowler_dismissals, x='Bowler', y='Dismissals',
                                         title=f'Top 10 Bowlers Who Dismissed {selected_batsman}')
                            fig.update_layout(height=400)
                            st.plotly_chart(fig, use_container_width=True)

            # Head-to-Head Analysis
            st.subheader("🤝 Head-to-Head Analysis")

            bowlers = get_available_bowlers(ball)
            if bowlers:
                selected_bowler = st.selectbox("Select Bowler for Head-to-Head", bowlers, key="h2h_bowler")

                h2h_stats = get_player_head_to_head(ball, selected_batsman, selected_bowler)

                if h2h_stats:
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Runs", h2h_stats['runs'])
                    with col2:
                        st.metric("Balls", h2h_stats['balls'])
                    with col3:
                        st.metric("Strike Rate", f"{h2h_stats['strike_rate']:.2f}")
                    with col4:
                        st.metric("Dismissals", h2h_stats['dismissals'])
                else:
                    st.info(f"No head-to-head data available for {selected_batsman} vs {selected_bowler}")

            # Scoring Rate by Over
            st.subheader("⏱️ Scoring Rate by Over")
            if 'over' in batsman_data.columns:
                over_stats = batsman_data.groupby('over').agg({
                    'runs_batsman': 'sum',
                    'ball': 'count'
                }).reset_index()
                over_stats.columns = ['Over', 'Runs', 'Balls']
                over_stats['Run Rate'] = (over_stats['Runs'] / over_stats['Balls'] * 6).round(2)

                if not over_stats.empty:
                    fig = px.bar(over_stats, x='Over', y='Run Rate',
                                 title=f'Run Rate by Over for {selected_batsman}',
                                 color='Run Rate', color_continuous_scale='Viridis')
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

        else:
            st.warning(f"No batting data available for {selected_batsman}")
    else:
        st.info("No batsman data available. Please check the ball-by-ball data file.")
else:
    st.error("Unable to load ball-by-ball data. Please check the data file.")