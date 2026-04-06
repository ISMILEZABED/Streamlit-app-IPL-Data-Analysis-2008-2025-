import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data
from utils.helper import get_team_stats, get_available_teams

st.set_page_config(page_title="Team Analysis", page_icon="🏆", layout="wide")

# Load data
ball, matches, players, teams = load_data()

st.title("🏆 Team Performance Analysis")
st.markdown("### Comprehensive team statistics and head-to-head records")

if matches is not None:
    # Get all teams
    all_teams = get_available_teams(matches)

    if all_teams:
        selected_team = st.selectbox("Select Team", all_teams)

        # Get team stats
        team_stats = get_team_stats(matches, selected_team)

        if team_stats:
            # Display key metrics
            st.markdown("### 📊 Team Overview")
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Matches", team_stats['total_matches'])
            with col2:
                st.metric("Wins", team_stats['wins'])
            with col3:
                st.metric("Losses", team_stats['losses'])
            with col4:
                st.metric("Win Percentage", f"{team_stats['win_percentage']:.1f}%")

            st.markdown("---")

            # Season-wise Performance
            st.subheader("📈 Season-wise Performance")

            if team_stats['season_stats'] is not None and not team_stats['season_stats'].empty:
                fig = px.line(team_stats['season_stats'], x='season', y='wins',
                              title=f'Season-wise Wins for {selected_team}',
                              markers=True)
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)

                fig2 = px.line(team_stats['season_stats'], x='season', y='win_percentage',
                               title=f'Season-wise Win Percentage for {selected_team}',
                               markers=True)
                fig2.update_layout(height=400)
                st.plotly_chart(fig2, use_container_width=True)

                with st.expander("View Season-wise Details"):
                    st.dataframe(team_stats['season_stats'])
            else:
                st.info("No season-wise data available")

        # Head-to-Head Analysis
        st.subheader("🤝 Head-to-Head Analysis")

        col1, col2 = st.columns(2)

        with col1:
            opponent = st.selectbox("Select Opponent", [t for t in all_teams if t != selected_team])

            # Get head-to-head matches
            h2h_matches = matches[
                ((matches['team1'] == selected_team) & (matches['team2'] == opponent)) |
                ((matches['team1'] == opponent) & (matches['team2'] == selected_team))
                ]

            if len(h2h_matches) > 0:
                total_matches = len(h2h_matches)
                wins = h2h_matches[h2h_matches['winner'] == selected_team].shape[
                    0] if 'winner' in h2h_matches.columns else 0
                losses = h2h_matches[h2h_matches['winner'] == opponent].shape[
                    0] if 'winner' in h2h_matches.columns else 0

                col1a, col2a, col3a = st.columns(3)
                with col1a:
                    st.metric("Total Matches", total_matches)
                with col2a:
                    st.metric(f"{selected_team} Wins", wins)
                with col3a:
                    st.metric(f"{opponent} Wins", losses)

                # Show recent matches
                with st.expander("View Head-to-Head Match History"):
                    display_cols = []
                    if 'match_date' in h2h_matches.columns:
                        display_cols.append('match_date')
                    if 'team1' in h2h_matches.columns:
                        display_cols.append('team1')
                    if 'team2' in h2h_matches.columns:
                        display_cols.append('team2')
                    if 'winner' in h2h_matches.columns:
                        display_cols.append('winner')

                    if display_cols:
                        recent_h2h = h2h_matches.sort_values('match_date',
                                                             ascending=False) if 'match_date' in h2h_matches.columns else h2h_matches
                        st.dataframe(recent_h2h[display_cols].head(20))

        with col2:
            # Venue Performance
            st.subheader("🏟️ Venue Performance")

            team_matches = matches[(matches['team1'] == selected_team) | (matches['team2'] == selected_team)]

            if 'city' in team_matches.columns:
                venue_stats = team_matches.groupby('city').agg({
                    'winner': lambda x: (x == selected_team).sum() if 'winner' in team_matches.columns else 0,
                    'match_id': 'count'
                }).reset_index()
                venue_stats.columns = ['Venue', 'Wins', 'Matches']
                venue_stats['Win %'] = (venue_stats['Wins'] / venue_stats['Matches'] * 100).round(1)
                venue_stats = venue_stats.sort_values('Matches', ascending=False).head(10)

                if not venue_stats.empty:
                    fig = px.bar(venue_stats, x='Venue', y='Win %',
                                 title=f'Win Percentage by Venue for {selected_team}',
                                 color='Win %', color_continuous_scale='Greens')
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)

                    with st.expander("View Venue-wise Details"):
                        st.dataframe(venue_stats)

        # Toss Analysis
        st.subheader("🎲 Toss Analysis")

        team_matches = matches[(matches['team1'] == selected_team) | (matches['team2'] == selected_team)]

        if 'toss_winner' in team_matches.columns and 'toss_decision' in team_matches.columns:
            toss_wins = team_matches[team_matches['toss_winner'] == selected_team].shape[0]
            toss_percentage = (toss_wins / len(team_matches) * 100) if len(team_matches) > 0 else 0

            col1a, col2a = st.columns(2)
            with col1a:
                st.metric("Toss Wins", toss_wins)
            with col2a:
                st.metric("Toss Win %", f"{toss_percentage:.1f}%")

            # Toss decision analysis
            toss_decisions = team_matches[team_matches['toss_winner'] == selected_team]['toss_decision'].value_counts()

            if not toss_decisions.empty:
                fig = px.pie(values=toss_decisions.values, names=toss_decisions.index,
                             title=f'Toss Decisions for {selected_team}')
                st.plotly_chart(fig, use_container_width=True)

            # Win after toss decision
            if 'winner' in team_matches.columns:
                col1b, col2b = st.columns(2)

                with col1b:
                    bat_first_wins = team_matches[
                        (team_matches['toss_winner'] == selected_team) &
                        (team_matches['toss_decision'] == 'bat') &
                        (team_matches['winner'] == selected_team)
                        ].shape[0]
                    bat_first_total = team_matches[
                        (team_matches['toss_winner'] == selected_team) &
                        (team_matches['toss_decision'] == 'bat')
                        ].shape[0]
                    bat_win_pct = (bat_first_wins / bat_first_total * 100) if bat_first_total > 0 else 0
                    st.metric("Win % When Batting First", f"{bat_win_pct:.1f}%")

                with col2b:
                    field_first_wins = team_matches[
                        (team_matches['toss_winner'] == selected_team) &
                        (team_matches['toss_decision'] == 'field') &
                        (team_matches['winner'] == selected_team)
                        ].shape[0]
                    field_first_total = team_matches[
                        (team_matches['toss_winner'] == selected_team) &
                        (team_matches['toss_decision'] == 'field')
                        ].shape[0]
                    field_win_pct = (field_first_wins / field_first_total * 100) if field_first_total > 0 else 0
                    st.metric("Win % When Fielding First", f"{field_win_pct:.1f}%")

        # Margin of Victory Analysis
        st.subheader("📊 Margin of Victory Analysis")

        team_wins = team_matches[
            team_matches['winner'] == selected_team] if 'winner' in team_matches.columns else pd.DataFrame()

        if not team_wins.empty:
            col1c, col2c = st.columns(2)

            with col1c:
                if 'win_by_runs' in team_wins.columns:
                    runs_wins = team_wins[team_wins['win_by_runs'].notna() & (team_wins['win_by_runs'] > 0)]
                    if not runs_wins.empty:
                        fig = px.histogram(runs_wins, x='win_by_runs',
                                           title=f'Distribution of Wins by Runs for {selected_team}',
                                           nbins=20)
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)

            with col2c:
                if 'win_by_wickets' in team_wins.columns:
                    wickets_wins = team_wins[team_wins['win_by_wickets'].notna() & (team_wins['win_by_wickets'] > 0)]
                    if not wickets_wins.empty:
                        fig = px.histogram(wickets_wins, x='win_by_wickets',
                                           title=f'Distribution of Wins by Wickets for {selected_team}',
                                           nbins=10)
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No team data available. Please check the matches data file.")
else:
    st.error("Unable to load matches data. Please check the data file.")