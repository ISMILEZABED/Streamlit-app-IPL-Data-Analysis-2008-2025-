import streamlit as st
import pandas as pd
import io
from datetime import datetime
from utils.data_loader import load_data, get_available_players, get_available_teams
from utils.helper import get_top_batsmen, get_top_bowlers

st.set_page_config(page_title="Reports", page_icon="📄", layout="wide")

st.title("📄 Export & Reports")
st.markdown("### Generate and export customized reports")

# Load data
ball, matches, players, teams = load_data()

if ball is not None and matches is not None:
    report_type = st.selectbox(
        "Select Report Type",
        ["Player Report", "Team Report", "Season Report", "Top Performers Report"]
    )

    if report_type == "Player Report":
        players_list = get_available_players(ball)
        selected_player = st.selectbox("Select Player", players_list)

        if st.button("Generate Report", type="primary"):
            with st.spinner("Generating player report..."):
                # Get player data
                batting_data = ball[ball['batsman'] == selected_player] if 'batsman' in ball.columns else pd.DataFrame()
                bowling_data = ball[ball['bowler'] == selected_player] if 'bowler' in ball.columns else pd.DataFrame()

                # Create report
                report = []

                report.append("=" * 60)
                report.append(f"IPL PLAYER REPORT - {selected_player}")
                report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                report.append("=" * 60)

                if len(batting_data) > 0:
                    report.append("\nBATTING STATISTICS")
                    report.append("-" * 40)
                    runs = batting_data['runs_batsman'].sum()
                    balls = len(batting_data)
                    strike_rate = (runs / balls * 100) if balls > 0 else 0
                    fours = batting_data[batting_data['runs_batsman'] == 4].shape[0]
                    sixes = batting_data[batting_data['runs_batsman'] == 6].shape[0]
                    dismissals = batting_data[batting_data['is_wicket'] == True].shape[
                        0] if 'is_wicket' in batting_data.columns else 0
                    average = runs / dismissals if dismissals > 0 else runs

                    report.append(f"Total Runs: {runs}")
                    report.append(f"Balls Faced: {balls}")
                    report.append(f"Strike Rate: {strike_rate:.2f}")
                    report.append(f"Average: {average:.2f}")
                    report.append(f"Fours: {fours}")
                    report.append(f"Sixes: {sixes}")

                if len(bowling_data) > 0:
                    report.append("\nBOWLING STATISTICS")
                    report.append("-" * 40)
                    wickets = bowling_data[bowling_data['is_wicket'] == True].shape[
                        0] if 'is_wicket' in bowling_data.columns else 0
                    runs_conceded = bowling_data['runs_batsman'].sum()
                    balls_bowled = len(bowling_data)
                    economy = (runs_conceded / (balls_bowled / 6)) if balls_bowled > 0 else 0
                    average = runs_conceded / wickets if wickets > 0 else runs_conceded
                    strike_rate = balls_bowled / wickets if wickets > 0 else 0

                    report.append(f"Wickets: {wickets}")
                    report.append(f"Runs Conceded: {runs_conceded}")
                    report.append(f"Economy: {economy:.2f}")
                    report.append(f"Average: {average:.2f}")
                    report.append(f"Strike Rate: {strike_rate:.2f}")
                    report.append(f"Balls Bowled: {balls_bowled}")

                report_text = "\n".join(report)

                st.code(report_text, language="text")

                # Download button
                st.download_button(
                    label="Download Report",
                    data=report_text,
                    file_name=f"{selected_player}_report_{datetime.now().strftime('%Y%m%d')}.txt",
                    mime="text/plain"
                )

    elif report_type == "Top Performers Report":
        st.subheader("Top Performers Report")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Top Batsmen")
            top_batsmen = get_top_batsmen(ball, min_balls=100, limit=20)
            if not top_batsmen.empty:
                st.dataframe(top_batsmen)
            else:
                st.info("No batsmen data available")

        with col2:
            st.markdown("### Top Bowlers")
            top_bowlers = get_top_bowlers(ball, min_balls=60, limit=20)
            if not top_bowlers.empty:
                st.dataframe(top_bowlers)
            else:
                st.info("No bowlers data available")

        if st.button("Export Top Performers"):
            try:
                # Try to use xlsxwriter, fallback to CSV if not available
                output = io.BytesIO()

                # Create CSV as fallback
                csv_output = io.StringIO()

                with st.spinner("Creating report..."):
                    # Write batsmen data
                    if not top_batsmen.empty:
                        csv_output.write("TOP BATSMEN\n")
                        top_batsmen.to_csv(csv_output, index=False)
                        csv_output.write("\n\n")

                    # Write bowlers data
                    if not top_bowlers.empty:
                        csv_output.write("TOP BOWLERS\n")
                        top_bowlers.to_csv(csv_output, index=False)
                        csv_output.write("\n\n")

                    # Add team stats
                    if 'team1' in matches.columns and 'winner' in matches.columns:
                        teams_list = get_available_teams(matches)
                        team_stats = []
                        for team in teams_list:
                            team_matches = matches[(matches['team1'] == team) | (matches['team2'] == team)]
                            wins = team_matches[team_matches['winner'] == team].shape[0]
                            team_stats.append({
                                'Team': team,
                                'Matches': len(team_matches),
                                'Wins': wins,
                                'Win %': (wins / len(team_matches) * 100) if len(team_matches) > 0 else 0
                            })
                        team_df = pd.DataFrame(team_stats).sort_values('Wins', ascending=False)

                        csv_output.write("\n\nTEAM STATISTICS\n")
                        team_df.to_csv(csv_output, index=False)

                    csv_text = csv_output.getvalue()

                    # Try Excel export, fallback to CSV
                    try:
                        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                            if not top_batsmen.empty:
                                top_batsmen.to_excel(writer, sheet_name='Top Batsmen', index=False)
                            if not top_bowlers.empty:
                                top_bowlers.to_excel(writer, sheet_name='Top Bowlers', index=False)
                            if 'team_df' in locals():
                                team_df.to_excel(writer, sheet_name='Team Stats', index=False)

                        output.seek(0)
                        st.download_button(
                            label="Download Excel Report",
                            data=output,
                            file_name=f"ipl_top_performers_{datetime.now().strftime('%Y%m%d')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
                    except:
                        # Fallback to CSV
                        st.download_button(
                            label="Download CSV Report",
                            data=csv_text,
                            file_name=f"ipl_top_performers_{datetime.now().strftime('%Y%m%d')}.csv",
                            mime="text/csv"
                        )
                        st.info("Excel export not available, downloaded as CSV instead")

            except Exception as e:
                st.error(f"Error generating report: {str(e)}")