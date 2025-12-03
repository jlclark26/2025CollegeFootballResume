import requests
import pandas as pd

SEASON_YEAR = 2025  # change to whatever season you want

def fetch_espn_scoreboard(year):
    """
    Pull all FBS college football games for a season
    using ESPN's hidden JSON API.
    """
    base_url = "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard"

    # Big date window that covers the whole season
    # Adjust if your season dates differ
    params = {
        "groups": 80,  # FBS
        "dates": f"{year}0820-{year}1231",  # Aug 20 to Dec 31
        "limit": 900   # enough to cover all FBS games in that window
    }

    resp = requests.get(base_url, params=params)
    resp.raise_for_status()
    data = resp.json()

    events = data.get("events", [])
    print(f"Got {len(events)} events from ESPN")

    rows = []

    for event in events:
        competitions = event.get("competitions")
        if not competitions:
            continue

        comp = competitions[0]

        status = comp.get("status", {}).get("type", {})
        # Only finished games
        if not status.get("completed", False):
            continue

        competitors = comp.get("competitors", [])
        if len(competitors) != 2:
            continue

        # Identify home and away
        home = next(c for c in competitors if c.get("homeAway") == "home")
        away = next(c for c in competitors if c.get("homeAway") == "away")

        def parse_score(c):
            s = c.get("score")
            return int(s) if s not in (None, "", " ") else None

        home_team = home["team"]["displayName"]
        away_team = away["team"]["displayName"]
        home_points = parse_score(home)
        away_points = parse_score(away)

        # Some extra metadata
        neutral_site = comp.get("neutralSite", False)
        date = event.get("date")
        week_info = data.get("week", {})
        week_num = week_info.get("number")

        rows.append({
            "game_id": event.get("id"),
            "date": date,
            "week": week_num,
            "home_team": home_team,
            "away_team": away_team,
            "home_points": home_points,
            "away_points": away_points,
            "neutral_site": neutral_site,
        })

    games_df = pd.DataFrame(rows)
    return games_df


def to_team_game_format(games_df):
    """
    Convert one row per game -> one row per team per game.
    This is the format you want for resume scoring.
    """
    team_rows = []

    for _, g in games_df.iterrows():
        # Home team view
        team_rows.append({
            "game_id": g["game_id"],
            "date": g["date"],
            "week": g["week"],
            "team": g["home_team"],
            "opponent": g["away_team"],
            "team_points": g["home_points"],
            "opp_points": g["away_points"],
            "location": "home" if not g["neutral_site"] else "neutral",
        })

        # Away team view
        team_rows.append({
            "game_id": g["game_id"],
            "date": g["date"],
            "week": g["week"],
            "team": g["away_team"],
            "opponent": g["home_team"],
            "team_points": g["away_points"],
            "opp_points": g["home_points"],
            "location": "away" if not g["neutral_site"] else "neutral",
        })

    df_team_games = pd.DataFrame(team_rows)

    # Add result and margin
    df_team_games["team_won"] = (df_team_games["team_points"] > df_team_games["opp_points"]).astype(int)
    df_team_games["margin"] = df_team_games["team_points"] - df_team_games["opp_points"]

    return df_team_games


if __name__ == "__main__":
    games_df = fetch_espn_scoreboard(SEASON_YEAR)
    print("Unique games:", len(games_df))

    team_games_df = to_team_game_format(games_df)
    print("Team game rows:", len(team_games_df))

    # Save both
    games_df.to_csv(f"cfb_{SEASON_YEAR}_games_raw.csv", index=False)
    team_games_df.to_csv(f"cfb_{SEASON_YEAR}_team_games.csv", index=False)

    print("Saved cfb data for season", SEASON_YEAR)
