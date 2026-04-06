import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data
from utils.helper import calculate_strike_rate, calculate_economy, get_top_batsmen, get_top_bowlers

st.set_page_config(page_title="Advanced Stats", page_icon="📈", layout="wide")

# Load data
ball, matches, players, teams = load_data()

st.title("📈 Advanced Cricket Metrics")
st.markdown("### In-depth statistical analysis and advanced metrics")

if ball is not None:
    # Check if required columns exist
    has_batsman = 'batsman' in ball.columns
    has_bowler = 'bowler' in ball.columns
    has_runs = 'runs_batsman' in ball.columns
    has_wickets = 'is_wicket' in ball.columns
    has_season = 'season' in ball.columns
    has_over = 'over' in ball.columns

    if has_batsman and has_runs:
        # Strike Rate Analysis
        st.subheader("⚡ Strike Rate Analysis")

        # Get batsmen with minimum 100 balls
        batsmen_stats = ball.groupby('batsman').agg({
            'runs_batsman': 'sum',
            'ball': 'count'
        }).reset_index()
        batsmen_stats.columns = ['Batsman', 'Runs', 'Balls']
        batsmen_stats = batsmen_stats[batsmen_stats['Balls'] >= 100]

        if not batsmen_stats.empty:
            batsmen_stats['Strike Rate'] = (batsmen_stats['Runs'] / batsmen_stats['Balls'] * 100).round(2)
            top_strike_rate = batsmen_stats.nlargest(20, 'Strike Rate')

            fig = px.bar(top_strike_rate, x='Batsman', y='Strike Rate',
                         title='Top 20 Batsmen by Strike Rate (Min 100 Balls)',
                         color='Strike Rate', color_continuous_scale='Viridis')
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No batsmen with minimum 100 balls found")

        # Economy Rate Analysis
        st.subheader("💰 Economy Rate Analysis")

        if has_bowler:
            # Get bowlers with minimum 60 balls
            bowlers_stats = ball.groupby('bowler').agg({
                'runs_batsman': 'sum',
                'ball': 'count'
            }).reset_index()
            bowlers_stats.columns = ['Bowler', 'Runs', 'Balls']
            bowlers_stats = bowlers_stats[bowlers_stats['Balls'] >= 60]

            if not bowlers_stats.empty:
                bowlers_stats['Economy'] = (bowlers_stats['Runs'] / (bowlers_stats['Balls'] / 6)).round(2)
                best_economy = bowlers_stats.nsmallest(20, 'Economy')

                fig = px.bar(best_economy, x='Bowler', y='Economy',
                             title='Top 20 Bowlers by Economy Rate (Min 60 Balls)',
                             color='Economy', color_continuous_scale='Reds_r')
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No bowlers with minimum 60 balls found")

        # Batting Average vs Strike Rate
        st.subheader("📊 Batting Average vs Strike Rate")

        if has_wickets:
            # Fix: Use 'batsman' instead of 'Batsman' for merge
            dismissals = ball[ball['is_wicket'] == True].groupby('batsman').size().reset_index(name='Dismissals')
            dismissals.columns = ['batsman', 'Dismissals']

            batsmen_avg = batsmen_stats.rename(columns={'Batsman': 'batsman'})
            batsmen_avg = batsmen_avg.merge(dismissals, on='batsman', how='left').fillna(0)
            batsmen_avg['Average'] = batsmen_avg.apply(
                lambda x: x['Runs'] / x['Dismissals'] if x['Dismissals'] > 0 else x['Runs'], axis=1
            ).round(2)
            batsmen_avg = batsmen_avg[batsmen_avg['Runs'] > 500]

            if not batsmen_avg.empty:
                fig = px.scatter(batsmen_avg, x='Average', y='Strike Rate',
                                 text='batsman', size='Runs',
                                 title='Batting Average vs Strike Rate',
                                 labels={'Average': 'Batting Average', 'Strike Rate': 'Strike Rate'})
                fig.update_traces(textposition='top center')
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)

        # Dot Ball Percentage
        st.subheader("⚪ Dot Ball Analysis")

        if has_bowler:
            dot_balls = ball[ball['runs_batsman'] == 0].groupby('bowler').size().reset_index(name='Dot Balls')
            total_balls = ball.groupby('bowler').size().reset_index(name='Total Balls')
            dot_analysis = total_balls.merge(dot_balls, on='bowler', how='left').fillna(0)
            dot_analysis['Dot %'] = (dot_analysis['Dot Balls'] / dot_analysis['Total Balls'] * 100).round(2)
            dot_analysis = dot_analysis[dot_analysis['Total Balls'] >= 100]
            top_dot = dot_analysis.nlargest(20, 'Dot %')

            if not top_dot.empty:
                fig = px.bar(top_dot, x='bowler', y='Dot %',
                             title='Top 20 Bowlers by Dot Ball Percentage (Min 100 Balls)',
                             color='Dot %', color_continuous_scale='Blues')
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)

        # Boundary Percentage
        st.subheader("🎯 Boundary Analysis")

        boundaries = ball[ball['runs_batsman'].isin([4, 6])].groupby('batsman').size().reset_index(name='Boundaries')
        total_batsman_balls = ball.groupby('batsman').size().reset_index(name='Total Balls')
        boundary_analysis = total_batsman_balls.merge(boundaries, on='batsman', how='left').fillna(0)
        boundary_analysis['Boundary %'] = (
                boundary_analysis['Boundaries'] / boundary_analysis['Total Balls'] * 100).round(2)
        boundary_analysis = boundary_analysis[boundary_analysis['Total Balls'] >= 100]
        top_boundary = boundary_analysis.nlargest(20, 'Boundary %')

        if not top_boundary.empty:
            fig = px.bar(top_boundary, x='batsman', y='Boundary %',
                         title='Top 20 Batsmen by Boundary Percentage (Min 100 Balls)',
                         color='Boundary %', color_continuous_scale='Greens')
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)

        # Powerplay Analysis (Overs 1-6)
        st.subheader("💪 Powerplay Analysis (Overs 1-6)")

        if has_over:
            powerplay = ball[ball['over'] <= 6]

            if not powerplay.empty and 'team_batting' in powerplay.columns:
                pp_runs = powerplay.groupby('team_batting')['runs_batsman'].sum().sort_values(ascending=False).head(
                    10).reset_index()
                pp_runs.columns = ['Team', 'Powerplay Runs']

                fig = px.bar(pp_runs, x='Team', y='Powerplay Runs',
                             title='Powerplay Runs by Team (Overs 1-6)',
                             color='Powerplay Runs', color_continuous_scale='Viridis')
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)

            if has_wickets and 'team_bowling' in powerplay.columns:
                pp_wickets = powerplay[powerplay['is_wicket'] == True].groupby('team_bowling').size().sort_values(
                    ascending=False).head(10).reset_index(name='Powerplay Wickets')

                fig = px.bar(pp_wickets, x='team_bowling', y='Powerplay Wickets',
                             title='Powerplay Wickets by Team (Overs 1-6)',
                             color='Powerplay Wickets', color_continuous_scale='Reds')
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)

        # Death Overs Analysis (Overs 16-20)
        st.subheader("💀 Death Overs Analysis (Overs 16-20)")

        if has_over:
            death = ball[ball['over'] >= 16]

            if not death.empty and 'team_batting' in death.columns:
                death_runs = death.groupby('team_batting')['runs_batsman'].sum().sort_values(ascending=False).head(
                    10).reset_index()
                death_runs.columns = ['Team', 'Death Overs Runs']

                fig = px.bar(death_runs, x='Team', y='Death Overs Runs',
                             title='Death Overs Runs by Team (Overs 16-20)',
                             color='Death Overs Runs', color_continuous_scale='Viridis')
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)

            if has_wickets and 'team_bowling' in death.columns:
                death_wickets = death[death['is_wicket'] == True].groupby('team_bowling').size().sort_values(
                    ascending=False).head(10).reset_index(name='Death Overs Wickets')

                fig = px.bar(death_wickets, x='team_bowling', y='Death Overs Wickets',
                             title='Death Overs Wickets by Team (Overs 16-20)',
                             color='Death Overs Wickets', color_continuous_scale='Reds')
                fig.update_layout(height=500)
                st.plotly_chart(fig, use_container_width=True)

        # Consistency Analysis
        st.subheader("📊 Consistency Analysis")

        if 'match_id' in ball.columns:
            top_batsmen_list = ball.groupby('batsman')['match_id'].nunique().sort_values(ascending=False).head(
                20).index.tolist()

            consistency_data = []
            for batsman in top_batsmen_list:
                batsman_matches = ball[ball['batsman'] == batsman].groupby('match_id')['runs_batsman'].sum()
                if len(batsman_matches) > 0:
                    consistency_data.append({
                        'Batsman': batsman,
                        'Avg Runs': batsman_matches.mean(),
                        'Std Dev': batsman_matches.std(),
                        'Matches': len(batsman_matches)
                    })

            if consistency_data:
                consistency_df = pd.DataFrame(consistency_data).sort_values('Avg Runs', ascending=False).head(15)

                fig = px.scatter(consistency_df, x='Avg Runs', y='Std Dev',
                                 text='Batsman', size='Matches',
                                 title='Batting Consistency: Average Runs vs Standard Deviation',
                                 labels={'Avg Runs': 'Average Runs per Match', 'Std Dev': 'Standard Deviation'})
                fig.update_traces(textposition='top center')
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)

                st.info("""
                **Interpretation:**
                - **Higher Average Runs**: More consistent performance
                - **Lower Standard Deviation**: More consistent scoring pattern
                - Players in the top-left quadrant are most consistent
                """)

    else:
        st.warning("Required columns not found in the data. Please check the ball-by-ball data file structure.")
else:
    st.error("Unable to load ball-by-ball data. Please check the data file.")