import json
import requests
import sys

def fetch_projections():
    """
    Fetches projections from the PrizePicks API.

    Note: This API is often protected by PerimeterX/Cloudflare.
    If this request fails with a 403 or captcha, you may need to:
    1. Use a browser automation tool (like Selenium or Playwright).
    2. Copy the JSON response from your browser's network tab manually.
    """
    url = "https://api.prizepicks.com/projections"
    params = {
        "league_id": "7",  # NBA
        "per_page": "250",
        "single_stat": "true",
        "game_mode": "pickem"
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept": "application/json",
        "Referer": "https://app.prizepicks.com/"
    }

    try:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        # Check if we got a blocked response
        if hasattr(e, 'response') and e.response is not None:
             print(f"Status Code: {e.response.status_code}")
             # Peek at the content if it's text
             try:
                 print(f"Response start: {e.response.text[:200]}")
             except:
                 pass
        return None

def parse_nba_props(data):
    """
    Parses the PrizePicks API response to extract NBA props.
    """
    if not data or 'data' not in data:
        return []

    # 1. Index 'included' data for easy lookup
    included_map = {}
    if 'included' in data:
        for item in data['included']:
            key = (item['type'], item['id'])
            included_map[key] = item['attributes']
            # Also map by ID alone if types are distinct enough or for easier fallback
            included_map[item['id']] = item['attributes']

    # 2. Identify NBA League ID (usually 7, but let's verify if possible)
    nba_league_id = "7"
    # Optional: scan included leagues for "NBA" name to be sure
    for item in data.get('included', []):
        if item['type'] == 'league' and item['attributes'].get('name') == 'NBA':
            nba_league_id = item['id']
            break

    nba_props = []

    # 3. Iterate through projections
    for projection in data['data']:
        if projection['type'] != 'projection':
            continue

        # Check if it belongs to NBA
        try:
            league_ref = projection['relationships']['league']['data']
            if league_ref['id'] != nba_league_id:
                continue
        except KeyError:
            continue

        # Get Projection Attributes
        attributes = projection.get('attributes', {})

        # Get Player Details
        player_data = {}
        try:
            player_ref = projection['relationships']['new_player']['data']
            # Try to find player in included map
            # Key could be ('new_player', id) or just id
            player_key = (player_ref['type'], player_ref['id'])
            if player_key in included_map:
                player_data = included_map[player_key]
            elif player_ref['id'] in included_map:
                player_data = included_map[player_ref['id']]
        except KeyError:
            pass

        # Construct structured object
        prop = {
            "player_name": player_data.get('name'),
            "team": player_data.get('team'),
            "position": player_data.get('position'),
            "stat_type": attributes.get('stat_type'),
            "description": attributes.get('description'),
            "line_score": attributes.get('line_score'),
            "start_time": attributes.get('start_time'),
            "projection_id": projection.get('id')
        }

        nba_props.append(prop)

    return nba_props

def main():
    # Attempt to fetch
    print("Fetching projections...")
    data = fetch_projections()

    if not data:
        print("Failed to fetch live data. Please ensure you are not blocked by bot protection.")
        print("To test with a local file, you can load a JSON file manually in the script.")
        return

    nba_props = parse_nba_props(data)
    print(f"Found {len(nba_props)} NBA props.")

    # Save to file
    output_file = "nba_props.json"
    with open(output_file, "w") as f:
        json.dump(nba_props, f, indent=2)
    print(f"Saved structured data to {output_file}")

if __name__ == "__main__":
    main()
