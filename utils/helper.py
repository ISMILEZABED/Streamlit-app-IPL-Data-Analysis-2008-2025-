import pandas as pd
import numpy as np


def calculate_strike_rate(runs, balls):
    """Calculate batting strike rate"""
    if balls == 0:
        return 0
    return (runs / balls) * 100


def calculate_economy(runs, balls):
    """Calculate bowling economy rate"""
    overs = balls / 6
    if overs == 0:
        return 0
    return runs / overs


def calculate_average(runs, dismissals):
    """Calculate batting or bowling average"""
    if dismissals == 0:
        return runs if runs > 0 else 0
    return runs / dismissals


def get_top_batsmen(ball_data, min_balls=100, limit=10):
    """Get top batsmen by runs"""
    if ball_data is None or 'runs_batsman' not in ball_data.columns:
        return pd.DataFrame()

    if 'batsman' not in ball_data.columns:
        return pd.DataFrame()

    try:
        batsmen_stats = ball_data.groupby('batsman').agg({
            'runs_batsman': 'sum',
            'ball': 'count'
        }).reset_index()

        batsmen_stats.columns = ['batsman', 'runs', 'balls']

        # Add dismissals if available
        if 'is_wicket' in ball_data.columns:
            dismissals = ball_data[ball_data['is_wicket'] == True].groupby('batsman').size().reset_index(
                name='dismissals')
            batsmen_stats = batsmen_stats.merge(dismissals, on='batsman', how='left').fillna(0)
            batsmen_stats['average'] = calculate_average(batsmen_stats['runs'], batsmen_stats['dismissals'])
        else:
            batsmen_stats['average'] = batsmen_stats['runs']

        batsmen_stats = batsmen_stats[batsmen_stats['balls'] >= min_balls]
        batsmen_stats['strike_rate'] = calculate_strike_rate(batsmen_stats['runs'], batsmen_stats['balls'])
        batsmen_stats = batsmen_stats.sort_values('runs', ascending=False).head(limit)

        return batsmen_stats
    except Exception as e:
        print(f"Error in get_top_batsmen: {e}")
        return pd.DataFrame()


def get_top_bowlers(ball_data, min_balls=60, limit=10):
    """Get top bowlers by wickets"""
    if ball_data is None or 'bowler' not in ball_data.columns:
        return pd.DataFrame()

    try:
        bowlers_stats = ball_data.groupby('bowler').agg({
            'runs_batsman': 'sum',
            'ball': 'count'
        }).reset_index()

        bowlers_stats.columns = ['bowler', 'runs_conceded', 'balls_bowled']

        # Add wickets if available
        if 'is_wicket' in ball_data.columns:
            wickets = ball_data[ball_data['is_wicket'] == True].groupby('bowler').size().reset_index(name='wickets')
            bowlers_stats = bowlers_stats.merge(wickets, on='bowler', how='left').fillna(0)
        else:
            bowlers_stats['wickets'] = 0

        bowlers_stats = bowlers_stats[bowlers_stats['balls_bowled'] >= min_balls]
        bowlers_stats['economy'] = calculate_economy(bowlers_stats['runs_conceded'], bowlers_stats['balls_bowled'])
        bowlers_stats['average'] = calculate_average(bowlers_stats['runs_conceded'], bowlers_stats['wickets'])
        bowlers_stats = bowlers_stats.sort_values('wickets', ascending=False).head(limit)

        return bowlers_stats
    except Exception as e:
        print(f"Error in get_top_bowlers: {e}")
        return pd.DataFrame()


def get_team_stats(matches_data, team_name):
    """Get team statistics"""
    if matches_data is None or team_name is None:
        return None

    try:
        team_matches = matches_data[
            (matches_data['team1'] == team_name) |
            (matches_data['team2'] == team_name)
            ]

        if len(team_matches) == 0:
            return None

        total_matches = len(team_matches)

        # Calculate wins if winner column exists
        if 'winner' in team_matches.columns:
            wins = team_matches[team_matches['winner'] == team_name].shape[0]
            losses = total_matches - wins
            win_percentage = (wins / total_matches * 100) if total_matches > 0 else 0
        else:
            wins = 0
            losses = total_matches
            win_percentage = 0

        # Season-wise breakdown
        if 'season' in team_matches.columns:
            try:
                season_stats = []
                for season in team_matches['season'].unique():
                    season_data = team_matches[team_matches['season'] == season]
                    season_wins = season_data[season_data['winner'] == team_name].shape[
                        0] if 'winner' in season_data.columns else 0
                    season_stats.append({
                        'season': season,
                        'matches': len(season_data),
                        'wins': season_wins,
                        'win_percentage': (season_wins / len(season_data) * 100) if len(season_data) > 0 else 0
                    })
                season_stats_df = pd.DataFrame(season_stats).sort_values('season')
            except:
                season_stats_df = None
        else:
            season_stats_df = None

        stats = {
            'total_matches': total_matches,
            'wins': wins,
            'losses': losses,
            'win_percentage': win_percentage,
            'season_stats': season_stats_df
        }

        return stats
    except Exception as e:
        print(f"Error in get_team_stats: {e}")
        return None


def get_match_summary(matches_data, match_id):
    """Get detailed match summary"""
    if matches_data is None or 'match_id' not in matches_data.columns:
        return None

    try:
        match = matches_data[matches_data['match_id'] == match_id]
        if len(match) == 0:
            return None
        return match.iloc[0]
    except:
        return None


def calculate_run_rate_progression(ball_data, match_id=None):
    """Calculate run rate progression for a match or overall"""
    if ball_data is None or 'over' not in ball_data.columns or 'runs_batsman' not in ball_data.columns:
        return None

    try:
        if match_id and 'match_id' in ball_data.columns:
            data = ball_data[ball_data['match_id'] == match_id]
        else:
            data = ball_data

        over_runs = data.groupby('over')['runs_batsman'].mean().reset_index()
        over_runs.columns = ['over', 'avg_runs']
        over_runs['cumulative_runs'] = over_runs['avg_runs'].cumsum()
        over_runs['run_rate'] = over_runs['cumulative_runs'] / over_runs['over']

        return over_runs
    except Exception as e:
        print(f"Error in calculate_run_rate_progression: {e}")
        return None


def get_player_head_to_head(ball_data, batsman, bowler):
    """Get head-to-head statistics between a batsman and bowler"""
    if ball_data is None:
        return None

    try:
        if 'batsman' not in ball_data.columns or 'bowler' not in ball_data.columns:
            return None

        h2h_data = ball_data[
            (ball_data['batsman'] == batsman) &
            (ball_data['bowler'] == bowler)
            ]

        if len(h2h_data) == 0:
            return None

        runs = h2h_data['runs_batsman'].sum() if 'runs_batsman' in h2h_data.columns else 0
        balls = len(h2h_data)
        dismissals = h2h_data[h2h_data['is_wicket'] == True].shape[0] if 'is_wicket' in h2h_data.columns else 0
        strike_rate = calculate_strike_rate(runs, balls)

        return {
            'runs': runs,
            'balls': balls,
            'dismissals': dismissals,
            'strike_rate': strike_rate,
            'average': calculate_average(runs, dismissals)
        }
    except Exception as e:
        print(f"Error in get_player_head_to_head: {e}")
        return None


def get_available_batsmen(ball_data):
    """Get list of available batsmen"""
    if ball_data is None or 'batsman' not in ball_data.columns:
        return []
    return sorted(ball_data['batsman'].dropna().unique())


def get_available_bowlers(ball_data):
    """Get list of available bowlers"""
    if ball_data is None or 'bowler' not in ball_data.columns:
        return []
    return sorted(ball_data['bowler'].dropna().unique())


def get_available_teams(matches_data):
    """Get list of available teams"""
    if matches_data is None:
        return []

    teams = set()
    if 'team1' in matches_data.columns:
        teams.update(matches_data['team1'].dropna().unique())
    if 'team2' in matches_data.columns:
        teams.update(matches_data['team2'].dropna().unique())

    return sorted(teams)