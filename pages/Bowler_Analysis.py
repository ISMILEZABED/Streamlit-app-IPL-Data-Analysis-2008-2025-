import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data, get_available_bowlers
from utils.helper import calculate_economy, get_player_head_to_head, get_available_batsmen

st.set_page_config(page_title="Bowler Analysis", page_icon="🎯", layout="wide")

# Load data
ball, matches, players, teams = load_data()

st.title("🎯 Bowler Performance Analysis")
st.markdown("### Comprehensive bowling statistics and performance metrics")

if ball is not None:
    # Get unique bowlers
    bowlers = get_available_bowlers(ball)

    if bowlers:
        selected_bowler = st.selectbox("Select Bowler", bowlers)

        # Filter data for selected bowler
        bowler_data = ball[ball['bowler'] == selected_bowler]

        if len(bowler_data) > 0:
            # Calculate basic stats
            wickets = bowler_data[bowler_data['is_wicket'] == True].shape[
                0] if 'is_wicket' in bowler_data.columns else 0
            runs_conceded = bowler_data['runs_batsman'].sum()
            balls_bowled = len(bowler_data)
            overs_bowled = balls_bowled / 6
            economy = calculate_economy(runs_conceded, balls_bowled)

            fours_conceded = bowler_data[bowler_data['runs_batsman'] == 4].shape[0]
            sixes_conceded = bowler_data[bowler_data['runs_batsman'] == 6].shape[0]
            dot_balls = bowler_data[bowler_data['runs_batsman'] == 0].shape[0]

            average = runs_conceded / wickets if wickets > 0 else runs_conceded
            strike_rate = balls_bowled / wickets if wickets > 0 else 0

            # Display key metrics
            st.markdown("### 📊 Key Bowling Metrics")
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.metric("Wickets", f"{wickets:,}")
            with col2:
                st.metric("Economy Rate", f"{economy:.2f}")
            with col3:
                st.metric("Runs Conceded", f"{runs_conceded:,}")
            with col4:
                st.metric("Average", f"{average:.2f}")
            with col5:
                st.metric("Strike Rate", f"{strike_rate:.2f}")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Overs Bowled", f"{overs_bowled:.1f}")
            with col2:
                st.metric("Dot Balls", dot_balls)
            with col3:
                st.metric("Fours Conceded", fours_conceded)
            with col4:
                st.metric("Sixes Conceded", sixes_conceded)

            st.markdown("---")

            # Performance Charts
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Runs Conceded Distribution")
                runs_dist = bowler_data['runs_batsman'].value_counts().sort_index()
                if not runs_dist.empty:
                    fig = px.bar(x=runs_dist.index, y=runs_dist.values,
                                 title=f"Runs per Ball Distribution for {selected_bowler}",
                                 labels={'x': 'Runs per Ball', 'y': 'Frequency'})
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

            with col2:
                st.subheader("Wickets by Dismissal Type")
                if 'wicket_kind' in bowler_data.columns:
                    wicket_types = bowler_data[bowler_data['is_wicket'] == True][
                        'wicket_kind'].value_counts().reset_index()
                    if not wicket_types.empty:
                        wicket_types.columns = ['Dismissal Type', 'Count']
                        fig = px.pie(wicket_types, values='Count', names='Dismissal Type',
                                     title=f'Wicket Distribution for {selected_bowler}')
                        st.plotly_chart(fig, use_container_width=True)

            # Season-wise Performance
            st.subheader("📈 Season-wise Performance")
            if 'season' in bowler_data.columns:
                season_stats = bowler_data.groupby('season').agg({
                    'runs_batsman': 'sum',
                    'ball': 'count',
                    'is_wicket': 'sum' if 'is_wicket' in bowler_data.columns else lambda x: 0
                }).reset_index()
                season_stats.columns = ['Season', 'Runs', 'Balls', 'Wickets']
                season_stats['Economy'] = (season_stats['Runs'] / (season_stats['Balls'] / 6)).round(2)

                if not season_stats.empty:
                    col1, col2 = st.columns(2)
                    with col1:
                        fig = px.line(season_stats, x='Season', y='Wickets',
                                      title=f'Wickets by Season for {selected_bowler}',
                                      markers=True)
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)

                    with col2:
                        fig = px.line(season_stats, x='Season', y='Economy',
                                      title=f'Economy Rate by Season for {selected_bowler}',
                                      markers=True)
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)

                    with st.expander("View Season-wise Stats"):
                        st.dataframe(season_stats)

            # Wicket Analysis
            st.subheader("🎯 Wicket Analysis")

            col1, col2 = st.columns(2)

            with col1:
                # Top batsmen dismissed
                if 'batsman' in bowler_data.columns:
                    batsmen_dismissed = bowler_data[bowler_data['is_wicket'] == True]['batsman'].value_counts().head(
                        10).reset_index()
                    if not batsmen_dismissed.empty:
                        batsmen_dismissed.columns = ['Batsman', 'Wickets']
                        fig = px.bar(batsmen_dismissed, x='Batsman', y='Wickets',
                                     title=f'Top 10 Batsmen Dismissed by {selected_bowler}')
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)

            with col2:
                # Over-wise economy
                if 'over' in bowler_data.columns:
                    over_stats = bowler_data.groupby('over').agg({
                        'runs_batsman': 'sum',
                        'ball': 'count'
                    }).reset_index()
                    over_stats.columns = ['Over', 'Runs', 'Balls']
                    over_stats['Economy'] = (over_stats['Runs'] / (over_stats['Balls'] / 6)).round(2)

                    if not over_stats.empty:
                        fig = px.bar(over_stats, x='Over', y='Economy',
                                     title=f'Economy Rate by Over for {selected_bowler}',
                                     color='Economy', color_continuous_scale='Reds')
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)

            # Head-to-Head with Batsmen
            st.subheader("🤝 Head-to-Head with Top Batsmen")

            # Get top batsmen faced
            if 'batsman' in bowler_data.columns:
                top_batsmen = bowler_data.groupby('batsman').agg({
                    'runs_batsman': 'sum',
                    'ball': 'count',
                    'is_wicket': 'sum' if 'is_wicket' in bowler_data.columns else lambda x: 0
                }).reset_index()
                top_batsmen.columns = ['Batsman', 'Runs', 'Balls', 'Wickets']
                top_batsmen = top_batsmen.nlargest(10, 'Balls')

                if not top_batsmen.empty:
                    top_batsmen['Strike Rate'] = (top_batsmen['Runs'] / top_batsmen['Balls'] * 100).round(2)
                    top_batsmen['Economy'] = (top_batsmen['Runs'] / (top_batsmen['Balls'] / 6)).round(2)

                    st.dataframe(top_batsmen.style.format({
                        'Runs': '{:.0f}',
                        'Strike Rate': '{:.2f}',
                        'Economy': '{:.2f}'
                    }))

                    # Visualization
                    fig = px.scatter(top_batsmen, x='Balls', y='Runs', size='Wickets',
                                     text='Batsman', title=f'Performance vs Top Batsmen for {selected_bowler}',
                                     labels={'Balls': 'Balls Faced', 'Runs': 'Runs Conceded'})
                    fig.update_traces(textposition='top center')
                    fig.update_layout(height=500)
                    st.plotly_chart(fig, use_container_width=True)

            # Comparison with league average
            st.subheader("📊 Performance vs League Average")

            if 'over' in bowler_data.columns and 'over' in ball.columns:
                # Calculate league average by over
                league_avg = ball.groupby('over')['runs_batsman'].mean().reset_index()
                league_avg.columns = ['Over', 'League_Avg_Runs']

                bowler_over_avg = bowler_data.groupby('over')['runs_batsman'].mean().reset_index()
                bowler_over_avg.columns = ['Over', 'Bowler_Avg_Runs']

                comparison = pd.merge(bowler_over_avg, league_avg, on='Over', how='outer').fillna(0)

                if not comparison.empty:
                    fig = px.line(comparison, x='Over', y=['Bowler_Avg_Runs', 'League_Avg_Runs'],
                                  title=f'{selected_bowler} vs League Average Runs per Over',
                                  labels={'value': 'Average Runs', 'variable': 'Type'})
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

        else:
            st.warning(f"No bowling data available for {selected_bowler}")
    else:
        st.info("No bowler data available. Please check the ball-by-ball data file.")
else:
    st.error("Unable to load ball-by-ball data. Please check the data file.")