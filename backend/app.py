#!/usr/bin/env python3
"""
FIFA World Cup Analytics Platform — Flask API Server

Serves pre-computed metrics and data for the frontend dashboard.
All data is loaded from pre-computed JSON files for sub-500ms responses.
"""

import json
import os
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Data directories
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
HIST_DIR = os.path.join(DATA_DIR, 'historical')
COMPUTED_DIR = os.path.join(DATA_DIR, 'computed')


def load_json(directory, filename):
    """Load a JSON file from the specified directory."""
    filepath = os.path.join(directory, filename)
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except json.JSONDecodeError:
        return None


# Pre-load all data at startup for fast responses
print("🔄 Loading data files...")
TOURNAMENTS = load_json(HIST_DIR, 'tournaments.json') or []
MATCHES = load_json(HIST_DIR, 'matches.json') or []
TEAMS = load_json(HIST_DIR, 'teams.json') or {}
TRENDS = load_json(COMPUTED_DIR, 'tournament_trends.json') or []
ERA_ANALYSIS = load_json(COMPUTED_DIR, 'era_analysis.json') or []
CONTINENTAL = load_json(COMPUTED_DIR, 'continental.json') or []
BALANCE = load_json(COMPUTED_DIR, 'competitive_balance.json') or {}
FIRST_GOAL = load_json(COMPUTED_DIR, 'first_goal_impact.json') or {}
CONSISTENCY = load_json(COMPUTED_DIR, 'team_consistency.json') or []
TACTICAL = load_json(COMPUTED_DIR, 'tactical_profiles.json') or {}
SHOTS = load_json(COMPUTED_DIR, 'shots_2022.json') or []
PRESSING = load_json(COMPUTED_DIR, 'pressing_2022.json') or []
print(f"✅ Data loaded: {len(TOURNAMENTS)} tournaments, {len(MATCHES)} matches")


# ─── STATIC FILE SERVING ──────────────────────────────────────

@app.route('/')
def serve_home():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(app.static_folder, path)


# ─── HISTORICAL API ENDPOINTS ──────────────────────────────────

@app.route('/api/tournaments')
def get_tournaments():
    """Get all tournament summaries."""
    return jsonify({
        "status": "success",
        "count": len(TOURNAMENTS),
        "data": TOURNAMENTS
    })


@app.route('/api/tournament/<int:year>/summary')
def get_tournament_summary(year):
    """Get summary for a specific tournament year."""
    tournament = next((t for t in TOURNAMENTS if t['year'] == year), None)
    if not tournament:
        return jsonify({"status": "error", "message": f"No tournament found for year {year}"}), 404

    year_matches = [m for m in MATCHES if m['year'] == year]
    trend = next((t for t in TRENDS if t['year'] == year), None)

    return jsonify({
        "status": "success",
        "data": {
            "tournament": tournament,
            "matches": year_matches,
            "metrics": trend
        }
    })


@app.route('/api/trends/goals')
def get_goal_trends():
    """Get goals-per-match trend across all tournaments."""
    return jsonify({
        "status": "success",
        "data": TRENDS,
        "description": "Goals per match = total_goals / total_matches for each tournament"
    })


@app.route('/api/trends/eras')
def get_era_analysis():
    """Get era-segmented analysis."""
    return jsonify({
        "status": "success",
        "data": ERA_ANALYSIS,
        "eras": ["Pre-1970 (1930-1966)", "1970-1998", "2002-2014", "2018-2022"]
    })


@app.route('/api/trends/continental')
def get_continental():
    """Get continental dominance data."""
    return jsonify({
        "status": "success",
        "data": CONTINENTAL
    })


@app.route('/api/trends/balance')
def get_competitive_balance():
    """Get competitive balance metrics."""
    return jsonify({
        "status": "success",
        "data": BALANCE,
        "methodology": {
            "shannon_entropy": "H = -Σ p(x) * log2(p(x)) where p(x) = wins/total for each team",
            "normalized_entropy": "H / log2(unique_winners), ranges 0 (monopoly) to 1 (perfect balance)"
        }
    })


@app.route('/api/trends/first-goal')
def get_first_goal_impact():
    """Get first goal impact analysis."""
    return jsonify({
        "status": "success",
        "data": FIRST_GOAL
    })


@app.route('/api/team/<name>/history')
def get_team_history(name):
    """Get historical performance for a specific team."""
    team_history = TEAMS.get('team_history', {})

    # Case-insensitive search
    team_data = None
    team_name = None
    for t, data in team_history.items():
        if t.lower() == name.lower():
            team_data = data
            team_name = t
            break

    if not team_data:
        return jsonify({"status": "error", "message": f"Team '{name}' not found"}), 404

    # Get consistency data
    consistency_entry = next((c for c in CONSISTENCY if c['team'].lower() == name.lower()), None)

    # Get team matches
    team_matches = [m for m in MATCHES if m['home'].lower() == name.lower() or m['away'].lower() == name.lower()]

    return jsonify({
        "status": "success",
        "data": {
            "team": team_name,
            "history": team_data,
            "consistency": consistency_entry,
            "matches": team_matches
        }
    })


@app.route('/api/teams/consistency')
def get_team_consistency():
    """Get team consistency rankings."""
    return jsonify({
        "status": "success",
        "count": len(CONSISTENCY),
        "data": CONSISTENCY,
        "methodology": {
            "consistency_score": "(titles * 4 + finals_lost * 3 + semi_finals * 2) / appearances",
            "knockout_conversion": "deep_runs / total_appearances"
        }
    })


@app.route('/api/comparison')
def get_comparison():
    """Compare two teams. Query params: team1, team2"""
    team1 = request.args.get('team1', '')
    team2 = request.args.get('team2', '')

    if not team1 or not team2:
        return jsonify({"status": "error", "message": "Both team1 and team2 query params required"}), 400

    team_history = TEAMS.get('team_history', {})
    data = {}

    for name in [team1, team2]:
        entry = None
        for t, d in team_history.items():
            if t.lower() == name.lower():
                entry = {"team": t, "history": d}
                consistency = next((c for c in CONSISTENCY if c['team'].lower() == name.lower()), None)
                if consistency:
                    entry["consistency"] = consistency
                break
        if entry:
            data[name] = entry
        else:
            return jsonify({"status": "error", "message": f"Team '{name}' not found"}), 404

    return jsonify({
        "status": "success",
        "data": data
    })


# ─── 2022 ANALYTICS API ENDPOINTS ──────────────────────────────

@app.route('/api/2022/overview')
def get_2022_overview():
    """Get 2022 World Cup overview."""
    tournament = next((t for t in TOURNAMENTS if t['year'] == 2022), None)
    wc_matches = [m for m in MATCHES if m['year'] == 2022]

    return jsonify({
        "status": "success",
        "data": {
            "tournament": tournament,
            "matches": wc_matches,
            "teams_analyzed": len(TACTICAL),
            "total_shots_tracked": len(SHOTS)
        }
    })


@app.route('/api/2022/teams')
def get_2022_teams():
    """Get list of teams with tactical data for 2022."""
    teams = [{"name": name, "matches": data["matches_played"]}
             for name, data in TACTICAL.items()]
    teams.sort(key=lambda x: x['name'])
    return jsonify({
        "status": "success",
        "data": teams
    })


@app.route('/api/2022/team/<name>/tactical')
def get_2022_tactical(name):
    """Get tactical profile for a 2022 team."""
    team_data = None
    team_name = None
    for t, data in TACTICAL.items():
        if t.lower() == name.lower():
            team_data = data
            team_name = t
            break

    if not team_data:
        return jsonify({"status": "error", "message": f"No 2022 data for team '{name}'"}), 404

    # Get team shots
    team_shots = [s for s in SHOTS if s['team'].lower() == name.lower()]

    # Get pressing data
    press = next((p for p in PRESSING if p['team'].lower() == name.lower()), None)

    return jsonify({
        "status": "success",
        "data": {
            "team": team_name,
            "profile": team_data,
            "shots": team_shots,
            "pressing": press
        }
    })


@app.route('/api/2022/shots')
def get_2022_shots():
    """Get all shot data for 2022 WC."""
    team = request.args.get('team', None)

    if team:
        filtered = [s for s in SHOTS if s['team'].lower() == team.lower()]
        return jsonify({"status": "success", "count": len(filtered), "data": filtered})

    return jsonify({
        "status": "success",
        "count": len(SHOTS),
        "data": SHOTS
    })


@app.route('/api/2022/pressing')
def get_2022_pressing():
    """Get pressing analysis data for all 2022 teams."""
    return jsonify({
        "status": "success",
        "count": len(PRESSING),
        "data": PRESSING,
        "methodology": {
            "pressures_per_90": "total_pressures / matches_played",
            "recoveries_per_90": "(tackles + interceptions) / matches_played"
        }
    })


@app.route('/api/2022/tactical-profiles')
def get_2022_profiles():
    """Get all tactical profiles for radar chart comparison."""
    profiles = []
    for name, data in TACTICAL.items():
        profiles.append({
            "team": name,
            "tactical_profile": data['tactical_profile'],
            "matches_played": data['matches_played'],
            "goals_scored": data['goals_scored'],
            "goals_conceded": data['goals_conceded'],
            "xg_for": data['xg_for'],
            "xg_against": data['xg_against'],
            "possession_pct": data['possession_pct']
        })

    profiles.sort(key=lambda x: x['team'])
    return jsonify({
        "status": "success",
        "count": len(profiles),
        "data": profiles
    })


# ─── ERROR HANDLERS ────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return jsonify({"status": "error", "message": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"status": "error", "message": "Internal server error"}), 500


if __name__ == '__main__':
    print("\n🏆 FIFA World Cup Analytics API")
    print("   http://localhost:5050")
    print("   Endpoints: /api/tournaments, /api/trends/goals, /api/2022/overview, ...")
    app.run(debug=True, port=5050)
