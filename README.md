# FIFA World Cup Analytics Platform

A visual analytics platform covering every FIFA World Cup from 1930 to 2022. Built with a Python/Flask backend serving pre-computed metrics and a vanilla HTML/CSS/JS frontend with Chart.js visualizations.

**Live Demo** -- https://fifa-wc-analytics.vercel.app

---

## Features

### Historical Dashboard (1930-2022)
- Goals per match trends across 22 tournaments
- Total goals and matches growth over time
- Draw rate and clean sheet percentage analysis
- Continental dominance breakdown (titles, semi-final appearances)
- Competitive balance metrics using Shannon entropy
- Team consistency scores and knockout conversion rates
- Head-to-head team comparison tool

### 2022 Tactical Analytics
- Tournament overview with key metrics (goals, xG, Golden Boot)
- Tactical radar profiles for all 32 teams
- xG vs actual goals comparison charts
- Pressing intensity analysis (pressures/90, success rate)
- Build-up play metrics (progressive passes, possession)
- Full team rankings table

### Methodology
- Transparent documentation of all data sources
- Mathematical formulas for every derived metric
- Reproducible computation pipeline

---

## Tech Stack

| Layer      | Technology                  |
|------------|-----------------------------|
| Backend    | Python 3, Flask, Pandas     |
| Frontend   | HTML5, CSS3, JavaScript     |
| Charts     | Chart.js 4.4                |
| Data       | Pre-computed JSON files     |
| Deployment | Vercel (serverless)         |

---

## Project Structure

```
fifa-wc-analytics/
  backend/
    app.py                  # Flask API server
    requirements.txt        # Python dependencies
    data/
      historical/           # Raw tournament data
        tournaments.json
        matches.json
        teams.json
      computed/             # Pre-computed metrics
        tournament_trends.json
        continental.json
        competitive_balance.json
        era_analysis.json
        first_goal_impact.json
        team_consistency.json
        tactical_profiles.json
        pressing_2022.json
        shots_2022.json
    ingest/
      build_historical.py   # Historical data pipeline
      compute_metrics.py    # Metric computation scripts
  frontend/
    index.html              # Home page
    historical.html         # Historical analysis dashboard
    analytics2022.html      # 2022 tactical analytics
    methodology.html        # Data sources and formulas
    css/
      style.css             # Design system (bento-style)
    assets/
      trophy.png            # World Cup trophy logo
```

---

## API Endpoints

### Historical

| Method | Endpoint                          | Description                        |
|--------|-----------------------------------|------------------------------------|
| GET    | `/api/tournaments`                | All tournament summaries           |
| GET    | `/api/tournament/<year>`          | Single tournament details          |
| GET    | `/api/trends/goals`               | Goals per match trend data         |
| GET    | `/api/trends/eras`                | Era-segmented analysis             |
| GET    | `/api/trends/continental`         | Continental dominance stats        |
| GET    | `/api/trends/balance`             | Competitive balance metrics        |
| GET    | `/api/trends/first-goal`          | First goal impact analysis         |
| GET    | `/api/team/<name>`                | Team historical performance        |
| GET    | `/api/teams/consistency`          | Team consistency rankings          |
| GET    | `/api/compare?team1=X&team2=Y`   | Head-to-head comparison            |

### 2022 Analytics

| Method | Endpoint                          | Description                        |
|--------|-----------------------------------|------------------------------------|
| GET    | `/api/2022/overview`              | Tournament overview and KPIs       |
| GET    | `/api/2022/teams`                 | List of teams with tactical data   |
| GET    | `/api/2022/tactical/<team>`       | Tactical profile for a team        |
| GET    | `/api/2022/pressing`              | Pressing analysis for all teams    |
| GET    | `/api/2022/profiles`              | All tactical profiles (radar data) |

---

## Local Development

### Prerequisites
- Python 3.8+
- pip

### Setup

```bash
# Clone the repository
git clone https://github.com/prithvi-kaizen/fifa-wc.git
cd fifa-wc

# Install dependencies
pip install -r backend/requirements.txt

# Start the development server
python backend/app.py
```

The application will be available at `http://localhost:5050`.

### Regenerate Computed Data

```bash
cd backend
python ingest/build_historical.py
python ingest/compute_metrics.py
```

---

## Data Sources

- **FIFA Official Archives** -- Tournament results and official records
- **Kaggle FIFA World Cup Dataset** -- Historical match results (1930-2014)
- **RSSSF** -- Independent football statistics archive for cross-verification
- **FBref** -- Match-level and player-level statistics for 2022
- **StatsBomb Open Data** -- Event-level data for 2022 World Cup (CC BY-NC-SA 4.0)

All derived metrics are documented on the Methodology page with exact formulas.

---

## License

This project is for educational and research purposes. Data sourced from publicly available datasets under their respective licenses.
