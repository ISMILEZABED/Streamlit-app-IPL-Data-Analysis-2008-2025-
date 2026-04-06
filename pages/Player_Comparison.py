import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from utils.data_loader import load_data, get_available_batsmen, get_available_bowlers
from utils.helper import calculate_strike_rate, calculate_economy

st.set_page_config(page_title="Player Comparison", page_icon="⚖️", layout="wide")

st.title("⚖️ Player Comparison Tool")
st.markdown("### Compare two players across multiple metrics")


# Define helper functions FIRST
def calculate_batting_metrics(data):
    """Calculate batting metrics"""
    runs = data['runs_batsman'].sum()
    balls = len(data)
    dismissals = data[data['is_wicket'] == True].shape[0] if 'is_wicket' in data.columns else 0

    average = runs / dismissals if dismissals > 0 else runs
    strike_rate = (runs / balls * 100) if balls > 0 else 0

    return {
        'runs': runs,
        'average': average,
        'strike_rate': strike_rate,
        'sixes': data[data['runs_batsman'] == 6].shape[0],
        'fours': data[data['runs_batsman'] == 4].shape[0],
        'matches': len(data['match_id'].unique()) if 'match_id' in data.columns else 0
    }


def calculate_bowling_metrics(data):
    """Calculate bowling metrics"""
    wickets = data[data['is_wicket'] == True].shape[0] if 'is_wicket' in data.columns else 0
    runs = data['runs_batsman'].sum()
    balls = len(data)

    economy = (runs / (balls / 6)) if balls > 0 else 0
    average = runs / wickets if wickets > 0 else runs
    strike_rate = balls / wickets if wickets > 0 else 0

    return {
        'wickets': wickets,
        'economy': economy,
        'average': average,
        'strike_rate': strike_rate,
        'runs_conceded': runs
    }


def go_figure_comparison(df, player1, player2):
    """Create comparison figure"""
    fig = go.Figure()

    fig.add_trace(go.Bar(
        name=player1,
        x=df['Metric'],
        y=df[player1],
        marker_color='#0066CC'
    ))

    fig.add_trace(go.Bar(
        name=player2,
        x=df['Metric'],
        y=df[player2],
        marker_color='#FF4B4B'
    ))

    fig.update_layout(
        title='Performance Comparison',
        barmode='group',
        height=500,
        showlegend=True
    )

    return fig


# Load data
ball, matches, players, teams = load_data()

if ball is not None:
    # Player type selection
    player_type = st.radio("Select Player Type", ["Batsmen", "Bowlers"], horizontal=True)

    col1, col2 = st.columns(2)

    if player_type == "Batsmen":
        batsmen = get_available_batsmen(ball)

        with col1:
            player1 = st.selectbox("Select First Batsman", batsmen, key="batsman1")
        with col2:
            player2 = st.selectbox("Select Second Batsman", batsmen, key="batsman2")

        if st.button("Compare Batsmen", type="primary"):
            # Get data for both players
            player1_data = ball[ball['batsman'] == player1]
            player2_data = ball[ball['batsman'] == player2]

            if len(player1_data) > 0 and len(player2_data) > 0:
                # Calculate metrics
                p1_metrics = calculate_batting_metrics(player1_data)
                p2_metrics = calculate_batting_metrics(player2_data)

                # Display comparison
                st.markdown("---")
                st.subheader("📊 Batting Comparison")

                # Metrics comparison
                metrics = ['Runs', 'Average', 'Strike Rate', 'Sixes', 'Fours', 'Matches']
                p1_values = [p1_metrics['runs'], p1_metrics['average'], p1_metrics['strike_rate'],
                             p1_metrics['sixes'], p1_metrics['fours'], p1_metrics['matches']]
                p2_values = [p2_metrics['runs'], p2_metrics['average'], p2_metrics['strike_rate'],
                             p2_metrics['sixes'], p2_metrics['fours'], p2_metrics['matches']]

                comparison_df = pd.DataFrame({
                    'Metric': metrics,
                    player1: p1_values,
                    player2: p2_values
                })

                st.dataframe(comparison_df.style.format({
                    player1: '{:.2f}',
                    player2: '{:.2f}'
                }))

                # Visual comparison
                fig = go_figure_comparison(comparison_df, player1, player2)
                st.plotly_chart(fig, use_container_width=True)

                # Season-wise comparison
                if 'season' in player1_data.columns and 'season' in player2_data.columns:
                    st.subheader("📈 Season-wise Performance Comparison")

                    # Create season-wise dataframes
                    p1_season = player1_data.groupby('season')['runs_batsman'].sum().reset_index()
                    p2_season = player2_data.groupby('season')['runs_batsman'].sum().reset_index()

                    p1_season.columns = ['Season', player1]
                    p2_season.columns = ['Season', player2]

                    # Merge to ensure all seasons are included
                    season_comp = pd.merge(p1_season, p2_season, on='Season', how='outer').fillna(0)
                    season_comp = season_comp.sort_values('Season')

                    # Create line chart with both players
                    fig = go.Figure()

                    fig.add_trace(go.Scatter(
                        x=season_comp['Season'],
                        y=season_comp[player1],
                        mode='lines+markers',
                        name=player1,
                        line=dict(color='#0066CC', width=2),
                        marker=dict(size=8)
                    ))

                    fig.add_trace(go.Scatter(
                        x=season_comp['Season'],
                        y=season_comp[player2],
                        mode='lines+markers',
                        name=player2,
                        line=dict(color='#FF4B4B', width=2),
                        marker=dict(size=8)
                    ))

                    fig.update_layout(
                        title='Runs by Season Comparison',
                        xaxis_title='Season',
                        yaxis_title='Runs',
                        height=500,
                        hovermode='x unified'
                    )

                    st.plotly_chart(fig, use_container_width=True)

                    # Show the data table
                    with st.expander("View Season-wise Data"):
                        st.dataframe(season_comp)

            else:
                st.warning("Insufficient data for comparison")

    else:  # Bowlers comparison
        bowlers = get_available_bowlers(ball)

        with col1:
            player1 = st.selectbox("Select First Bowler", bowlers, key="bowler1")
        with col2:
            player2 = st.selectbox("Select Second Bowler", bowlers, key="bowler2")

        if st.button("Compare Bowlers", type="primary"):
            player1_data = ball[ball['bowler'] == player1]
            player2_data = ball[ball['bowler'] == player2]

            if len(player1_data) > 0 and len(player2_data) > 0:
                p1_metrics = calculate_bowling_metrics(player1_data)
                p2_metrics = calculate_bowling_metrics(player2_data)

                st.markdown("---")
                st.subheader("🎯 Bowling Comparison")

                metrics = ['Wickets', 'Economy', 'Average', 'Strike Rate', 'Runs Conceded']
                p1_values = [p1_metrics['wickets'], p1_metrics['economy'], p1_metrics['average'],
                             p1_metrics['strike_rate'], p1_metrics['runs_conceded']]
                p2_values = [p2_metrics['wickets'], p2_metrics['economy'], p2_metrics['average'],
                             p2_metrics['strike_rate'], p2_metrics['runs_conceded']]

                comparison_df = pd.DataFrame({
                    'Metric': metrics,
                    player1: p1_values,
                    player2: p2_values
                })

                st.dataframe(comparison_df.style.format({
                    player1: '{:.2f}',
                    player2: '{:.2f}'
                }))

                fig = go_figure_comparison(comparison_df, player1, player2)
                st.plotly_chart(fig, use_container_width=True)

                # Season-wise comparison for bowlers
                if 'season' in player1_data.columns and 'season' in player2_data.columns:
                    st.subheader("📈 Season-wise Performance Comparison")

                    # Create season-wise dataframes for wickets
                    p1_season = player1_data.groupby('season').agg({
                        'runs_batsman': 'sum',
                        'is_wicket': 'sum' if 'is_wicket' in player1_data.columns else lambda x: 0
                    }).reset_index()
                    p2_season = player2_data.groupby('season').agg({
                        'runs_batsman': 'sum',
                        'is_wicket': 'sum' if 'is_wicket' in player2_data.columns else lambda x: 0
                    }).reset_index()

                    p1_season.columns = ['Season', 'Runs_Conceded', 'Wickets']
                    p2_season.columns = ['Season', 'Runs_Conceded', 'Wickets']

                    # Merge for wickets comparison
                    wickets_comp = pd.merge(
                        p1_season[['Season', 'Wickets']],
                        p2_season[['Season', 'Wickets']],
                        on='Season',
                        how='outer',
                        suffixes=(f'_{player1}', f'_{player2}')
                    ).fillna(0).sort_values('Season')

                    # Create wickets comparison chart
                    fig = go.Figure()

                    fig.add_trace(go.Scatter(
                        x=wickets_comp['Season'],
                        y=wickets_comp[f'Wickets_{player1}'],
                        mode='lines+markers',
                        name=player1,
                        line=dict(color='#0066CC', width=2),
                        marker=dict(size=8)
                    ))

                    fig.add_trace(go.Scatter(
                        x=wickets_comp['Season'],
                        y=wickets_comp[f'Wickets_{player2}'],
                        mode='lines+markers',
                        name=player2,
                        line=dict(color='#FF4B4B', width=2),
                        marker=dict(size=8)
                    ))

                    fig.update_layout(
                        title='Wickets by Season Comparison',
                        xaxis_title='Season',
                        yaxis_title='Wickets',
                        height=500,
                        hovermode='x unified'
                    )

                    st.plotly_chart(fig, use_container_width=True)

                    # Economy rate comparison
                    p1_economy = player1_data.groupby('season').apply(
                        lambda x: (x['runs_batsman'].sum() / (len(x) / 6)) if len(x) > 0 else 0
                    ).reset_index()
                    p2_economy = player2_data.groupby('season').apply(
                        lambda x: (x['runs_batsman'].sum() / (len(x) / 6)) if len(x) > 0 else 0
                    ).reset_index()

                    p1_economy.columns = ['Season', 'Economy']
                    p2_economy.columns = ['Season', 'Economy']

                    economy_comp = pd.merge(
                        p1_economy, p2_economy,
                        on='Season',
                        how='outer',
                        suffixes=(f'_{player1}', f'_{player2}')
                    ).fillna(0).sort_values('Season')

                    fig = go.Figure()

                    fig.add_trace(go.Scatter(
                        x=economy_comp['Season'],
                        y=economy_comp[f'Economy_{player1}'],
                        mode='lines+markers',
                        name=player1,
                        line=dict(color='#0066CC', width=2),
                        marker=dict(size=8)
                    ))

                    fig.add_trace(go.Scatter(
                        x=economy_comp['Season'],
                        y=economy_comp[f'Economy_{player2}'],
                        mode='lines+markers',
                        name=player2,
                        line=dict(color='#FF4B4B', width=2),
                        marker=dict(size=8)
                    ))

                    fig.update_layout(
                        title='Economy Rate by Season Comparison',
                        xaxis_title='Season',
                        yaxis_title='Economy Rate',
                        height=500,
                        hovermode='x unified'
                    )

                    st.plotly_chart(fig, use_container_width=True)

            else:
                st.warning("Insufficient data for comparison")

else:
    st.error("Unable to load ball data")