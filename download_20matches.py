import json
import requests
from pathlib import Path

#konfigurasi dataset
COMPETITION_ID = 11
SEASON_ID = 4
BARCELONA_ID = 217
JUMLAH_MATCH = 20

BASE_URL = "https://raw.githubusercontent.com/hudl/open-data/master/data"

#lokasi file
match_file = Path(f"data/matches/{COMPETITION_ID}/{SEASON_ID}.json")
events_dir = Path("data/events")
lineups_dir = Path("data/lineups")

events_dir.mkdir(parents=True, exist_ok=True)
lineups_dir.mkdir(parents=True, exist_ok=True)

#membaca seluruh metadata pertandingan La Liga 2018/2019
with open(match_file, "r", encoding="utf-8") as f:
    matches = json.load(f)

#memilih pertandingan yang melibatkan Barcelona
barcelona_matches = []

for match in matches:
    home_id = match.get("home_team", {}).get("home_team_id")
    away_id = match.get("away_team", {}).get("away_team_id")

    if BARCELONA_ID in [home_id, away_id]:
        barcelona_matches.append(match)

#mengurutkan pertandingan berdasarkan tanggal
barcelona_matches.sort(
    key=lambda x: (x.get("match_date", ""), x.get("kick_off", ""))
)

#mengambil 20 pertandingan pertama
selected_matches = barcelona_matches[:JUMLAH_MATCH]

print("=" * 55)
print("DAFTAR PERTANDINGAN BARCELONA")
print("=" * 55)

downloaded_matches = []

for i, match in enumerate(selected_matches, start=1):
    match_id = match["match_id"]

    home = match["home_team"]["home_team_name"]
    away = match["away_team"]["away_team_name"]

    print(f"{i:02d}. {match['match_date']} | {home} vs {away} | ID: {match_id}")

    #url data event dan lineup
    event_url = f"{BASE_URL}/events/{match_id}.json"
    lineup_url = f"{BASE_URL}/lineups/{match_id}.json"

    event_path = events_dir / f"{match_id}.json"
    lineup_path = lineups_dir / f"{match_id}.json"

    try:
        #mengunduh event
        if not event_path.exists():
            response = requests.get(event_url, timeout=60)
            response.raise_for_status()
            event_path.write_text(response.text, encoding="utf-8")

        #mengunduh lineup
        if not lineup_path.exists():
            response = requests.get(lineup_url, timeout=60)
            response.raise_for_status()
            lineup_path.write_text(response.text, encoding="utf-8")

        #memastikan JSON dapat dibaca
        with open(event_path, "r", encoding="utf-8") as f:
            json.load(f)

        with open(lineup_path, "r", encoding="utf-8") as f:
            json.load(f)

        downloaded_matches.append({
            "match_id": match_id,
            "match_date": match["match_date"],
            "home_team": home,
            "away_team": away
        })

        print("    Status: Berhasil")

    except Exception as e:
        print(f"    Status: Gagal - {e}")

with open("selected_matches.json", "w", encoding="utf-8") as f:
    json.dump(downloaded_matches, f, indent=4, ensure_ascii=False)

print("\n" + "=" * 55)
print(f"Total pertandingan terpilih : {len(selected_matches)}")
print(f"Berhasil diunduh             : {len(downloaded_matches)}")
print(f"Gagal                        : {len(selected_matches) - len(downloaded_matches)}")
print("Daftar pertandingan disimpan : selected_matches.json")
print("=" * 55)
