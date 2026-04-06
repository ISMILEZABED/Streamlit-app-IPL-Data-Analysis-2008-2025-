import pandas as pd
import streamlit as st
import os
from config import DATA_PATH, SUPPORTED_ENCODINGS


def detect_player_columns(df):
    """Detect player column names in dataframe"""
    if df is None:
        return None, None

    # Possible column names for batsman
    batsman_cols = ['batsman', 'batter', 'striker', 'Batsman', 'Batter']
    bowler_cols = ['bowler', 'Bowler']

    batsman_col = None
    bowler_col = None

    for col in batsman_cols:
        if col in df.columns:
            batsman_col = col
            break

    for col in bowler_cols:
        if col in df.columns:
            bowler_col = col
            break

    return batsman_col, bowler_col


@st.cache_data(ttl=3600)
def load_data():
    """Load all IPL data files with robust encoding handling"""

    data_files = {
        'ball': 'ball_by_ball_data.csv',
        'matches': 'ipl_matches_data.csv',
        'players': 'players-data-updated.csv',
        'teams': 'teams_data.csv'
    }

    loaded_data = {}

    for data_key, filename in data_files.items():
        file_path = os.path.join(DATA_PATH, filename)

        if not os.path.exists(file_path):
            st.warning(f"File not found: {file_path}")
            loaded_data[data_key] = None
            continue

        # Try different encodings
        df = None
        for encoding in SUPPORTED_ENCODINGS:
            try:
                df = pd.read_csv(file_path, encoding=encoding, low_memory=False)
                print(f"Successfully loaded {filename} with {encoding} encoding")
                break
            except (UnicodeDecodeError, UnicodeError):
                continue
            except Exception as e:
                print(f"Error loading {filename} with {encoding}: {e}")
                continue

        if df is None:
            # Last resort: try with error handling
            try:
                df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip', engine='python')
                print(f"Loaded {filename} with error handling")
            except Exception as e:
                st.error(f"Failed to load {filename}: {e}")
                df = None

        loaded_data[data_key] = df

    # Clean and standardize column names
    ball = loaded_data['ball']
    matches = loaded_data['matches']
    players = loaded_data['players']
    teams = loaded_data['teams']

    # Process ball-by-ball data - DETECT COLUMNS
    if ball is not None:
        ball.columns = ball.columns.str.strip().str.lower()

        # Print columns for debugging (remove in production)
        print("Ball data columns:", ball.columns.tolist())

        # Detect player columns
        batsman_col, bowler_col = detect_player_columns(ball)

        # Rename to standard names if found
        if batsman_col and batsman_col != 'batsman':
            ball.rename(columns={batsman_col: 'batsman'}, inplace=True)
        if bowler_col and bowler_col != 'bowler':
            ball.rename(columns={bowler_col: 'bowler'}, inplace=True)

        # Standardize other column names
        if 'batter_runs' in ball.columns:
            ball.rename(columns={'batter_runs': 'runs_batsman'}, inplace=True)
        elif 'runs' in ball.columns:
            ball.rename(columns={'runs': 'runs_batsman'}, inplace=True)

        if 'ball_number' in ball.columns:
            ball.rename(columns={'ball_number': 'ball'}, inplace=True)
        elif 'ball' in ball.columns:
            ball.rename(columns={'ball': 'ball'}, inplace=True)

        if 'season_id' in ball.columns:
            ball.rename(columns={'season_id': 'season'}, inplace=True)

        if 'over_number' in ball.columns:
            ball.rename(columns={'over_number': 'over'}, inplace=True)

        # Ensure numeric columns
        if 'runs_batsman' in ball.columns:
            ball['runs_batsman'] = pd.to_numeric(ball['runs_batsman'], errors='coerce').fillna(0)
        else:
            ball['runs_batsman'] = 0

        # Add derived columns
        if 'runs_batsman' in ball.columns:
            ball['is_boundary'] = ball['runs_batsman'].isin([4, 6])
            ball['is_six'] = ball['runs_batsman'] == 6
            ball['is_four'] = ball['runs_batsman'] == 4
            ball['is_dot'] = ball['runs_batsman'] == 0

        # Handle wicket column
        if 'is_wicket' in ball.columns:
            ball['is_wicket'] = ball['is_wicket'].astype(bool) if ball['is_wicket'].dtype == 'object' else ball[
                'is_wicket']
        else:
            ball['is_wicket'] = False

    # Process matches data
    if matches is not None:
        matches.columns = matches.columns.str.strip().str.lower()

        # Check for winner column variations
        winner_col = None
        for col in ['winner', 'match_winner', 'winning_team']:
            if col in matches.columns:
                winner_col = col
                break

        if winner_col and winner_col != 'winner':
            matches.rename(columns={winner_col: 'winner'}, inplace=True)

        # Convert match_date to datetime if exists
        if 'match_date' in matches.columns:
            try:
                matches['match_date'] = pd.to_datetime(matches['match_date'], format='%d-%m-%Y', errors='coerce')
            except:
                pass

        # Add season if not present
        if 'season' not in matches.columns and 'season_id' in matches.columns:
            matches['season'] = matches['season_id']

        # Fill missing winner values
        if 'winner' in matches.columns:
            matches['winner'] = matches['winner'].fillna('No Result')

        # Create result column if not exists
        if 'result' not in matches.columns:
            if 'win_by_runs' in matches.columns and 'win_by_wickets' in matches.columns:
                matches['result'] = matches.apply(
                    lambda x: f"Runs: {x['win_by_runs']}" if pd.notna(x['win_by_runs']) and x['win_by_runs'] > 0
                    else f"Wickets: {x['win_by_wickets']}" if pd.notna(x['win_by_wickets']) and x['win_by_wickets'] > 0
                    else "Completed", axis=1
                )
            else:
                matches['result'] = "Completed"

    # Process players data
    if players is not None:
        players.columns = players.columns.str.strip().str.lower()

        # Ensure player_name column exists
        if 'player_name' not in players.columns:
            if 'player_name2' in players.columns:
                players['player_name'] = players['player_name2']
            elif 'player_full_name' in players.columns:
                players['player_name'] = players['player_full_name']

    # Process teams data
    if teams is not None:
        teams.columns = teams.columns.str.strip().str.lower()
        if 'team_name' in teams.columns:
            teams['team_name'] = teams['team_name'].str.strip()

    return ball, matches, players, teams


@st.cache_data(ttl=3600)
def get_player_stats(ball_data, player_name, player_type='batsman'):
    """Get comprehensive player statistics"""

    if ball_data is None:
        return None

    if player_type == 'batsman':
        if 'batsman' not in ball_data.columns:
            return None
        player_data = ball_data[ball_data['batsman'] == player_name]
    else:
        if 'bowler' not in ball_data.columns:
            return None
        player_data = ball_data[ball_data['bowler'] == player_name]

    if len(player_data) == 0:
        return None

    # Batting stats
    runs = player_data['runs_batsman'].sum() if 'runs_batsman' in player_data.columns else 0
    balls_faced = len(player_data)
    strike_rate = (runs / balls_faced * 100) if balls_faced > 0 else 0

    fours = player_data[player_data['runs_batsman'] == 4].shape[0] if 'runs_batsman' in player_data.columns else 0
    sixes = player_data[player_data['runs_batsman'] == 6].shape[0] if 'runs_batsman' in player_data.columns else 0

    # Bowling stats
    if player_type == 'bowler':
        wickets = player_data[player_data['is_wicket'] == True].shape[0] if 'is_wicket' in player_data.columns else 0
        economy = (runs / (balls_faced / 6)) if balls_faced > 0 else 0
    else:
        wickets = None
        economy = None

    stats = {
        'runs': runs,
        'balls_faced': balls_faced,
        'strike_rate': strike_rate,
        'fours': fours,
        'sixes': sixes,
        'matches': len(player_data['match_id'].unique()) if 'match_id' in player_data.columns else 0,
        'wickets': wickets,
        'economy': economy
    }

    # Season-wise breakdown
    if 'season' in player_data.columns:
        try:
            season_stats = player_data.groupby('season').agg({
                'runs_batsman': 'sum',
                'match_id': 'nunique'
            }).reset_index()
            season_stats.columns = ['season', 'runs', 'matches']
            stats['season_stats'] = season_stats
        except:
            stats['season_stats'] = None

    return stats


@st.cache_data(ttl=3600)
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


def get_available_players(ball_data):
    """Get list of available players from ball data"""
    players = set()
    if ball_data is not None:
        if 'batsman' in ball_data.columns:
            players.update(ball_data['batsman'].dropna().unique())
        if 'bowler' in ball_data.columns:
            players.update(ball_data['bowler'].dropna().unique())
    return sorted(players)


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