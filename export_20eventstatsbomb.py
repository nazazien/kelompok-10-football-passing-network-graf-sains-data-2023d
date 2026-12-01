
import json
import csv
from pathlib import Path
from collections import defaultdict, Counter

#konfigurasi dataset
BARCELONA_ID = 217

SELECTED_MATCHES_FILE = Path("selected_matches.json")
EVENTS_DIR = Path("data/events")
LINEUPS_DIR = Path("data/lineups")
OUTPUT_DIR = Path("hasil_analisis")

OUTPUT_DIR.mkdir(exist_ok=True)

def read_json(path):  #ini fungsi buat load json
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

selected_matches = read_json(SELECTED_MATCHES_FILE) #membaca daftar 20 pertandingan yang sudah dipilih

nodes = {}#kumpulan node pemain Barcelona dari seluruh pertandingan
passes_raw = [] #seluruh data operan Barcelona
edge_weights = defaultdict(int) #bobot hubungan antar pemain
edge_matches = defaultdict(set)#pertandingan tempat hubungan operan ditemukan
match_summaries = [] #statistik setiap pertandingan

#ini buat cek barangkali ada file yang kurang oke
failed_matches = []
processed_matches = 0

#menghitung statistik validasi seluruh pertandingan
total_events = 0
total_pass_events = 0
pass_without_passer_or_recipient = 0
pass_with_recipient = 0
successful_passes = 0

outcome_counter = Counter()

#proses pengambilan data dari seluruh pertandingan
for match_info in selected_matches:
    MATCH_ID = match_info["match_id"]
    EVENT_FILE = EVENTS_DIR / f"{MATCH_ID}.json"
    LINEUP_FILE = LINEUPS_DIR / f"{MATCH_ID}.json"

    print(f"\nMemproses Match ID: {MATCH_ID}")

    # memeriksa keberadaan file event dan lineup
    missing_files = []
    if not EVENT_FILE.exists(): missing_files.append(EVENT_FILE.name)
    if not LINEUP_FILE.exists(): missing_files.append(LINEUP_FILE.name)
    if missing_files:
        failed_matches.append({
            "match_id": MATCH_ID,
            "problem": "File tidak ditemukan",
            "files": ", ".join(missing_files)
        })
        print("    GAGAL: File tidak ditemukan:", ", ".join(missing_files))
        continue

    # memeriksa apakah file JSON dapat dibaca
    try:
        events = read_json(EVENT_FILE)
        lineups = read_json(LINEUP_FILE)
        if not isinstance(events, list) or not isinstance(lineups, list):
            raise ValueError("Struktur JSON bukan berupa list")
    except (json.JSONDecodeError, OSError, ValueError) as error:
        failed_matches.append({
            "match_id": MATCH_ID,
            "problem": str(error),
            "files": f"{EVENT_FILE.name}, {LINEUP_FILE.name}"
        })
        print("    GAGAL: JSON tidak dapat diproses:", error)
        continue

    processed_matches += 1
    total_events += len(events)

    #statistik khusus pertandingan ini
    match_total_pass = 0
    match_pass_without_recipient = 0
    match_pass_with_recipient = 0
    match_successful_passes = 0

    for team in lineups: #mengambil data pemain Barcelona dari lineup
        team_id = team.get("team_id")
        team_name = team.get("team_name")

        #hanya mengambil pemain Barcelona
        if team_id != BARCELONA_ID:
            continue

        for player in team.get("lineup", []):

            player_id = player.get("player_id")

            if player_id is None:
                continue

            positions = [
                p.get("position")
                for p in player.get("positions", [])
                if p.get("position")
            ]

            if player_id not in nodes: #jika pemain sudah ditemukan di pertandingan sebelumnya, selanjutnya digabungkan informasi posisinya
                nodes[player_id] = {
                    "player_id": player_id,
                    "player_name": player.get("player_name"),
                    "team_id": team_id,
                    "team_name": team_name,
                    "jersey_number": player.get("jersey_number"),
                    "positions": set(positions)
                }
            else:
                nodes[player_id]["positions"].update(positions)

    for event in events:
        if event.get("type", {}).get("name") != "Pass":
            continue

        team = event.get("team") or {}
        if team.get("id") != BARCELONA_ID: #hanya mengambil operan yang dilakukan Barcelona
            continue

        total_pass_events += 1
        match_total_pass += 1

        #mengambil data pemain yang melakukan operan
        player = event.get("player") or {}
        pass_data = event.get("pass") or {}
        recipient = pass_data.get("recipient") or {}
        passer_id = player.get("id")
        recipient_id = recipient.get("id")

        #mengambil informasi outcome operan
        outcome = pass_data.get("outcome") or {}
        outcome_name = outcome.get("name")

        outcome_counter[
            outcome_name or "Completed (outcome kosong)"
        ] += 1

        if passer_id is None or recipient_id is None: #hanya mengambil operan yang memiliki passer dan recipient
            pass_without_passer_or_recipient += 1
            match_pass_without_recipient += 1
            continue

        pass_with_recipient += 1
        match_pass_with_recipient += 1
        position = event.get("position") or {}
        passes_raw.append({ #menyimpan seluruh data operan Barcelona, baik operan berhasil maupun gagal
            "match_id": MATCH_ID,
            "event_id": event.get("id"),
            "timestamp": event.get("timestamp"),
            "minute": event.get("minute"),
            "second": event.get("second"),
            "team_id": team.get("id"),
            "team_name": team.get("name"),
            "passer_id": passer_id,
            "passer_name": player.get("name"),
            "passer_position": position.get("name"),
            "recipient_id": recipient_id,
            "recipient_name": recipient.get("name"),
            "pass_length": pass_data.get("length"),
            "pass_angle": pass_data.get("angle"),
            "pass_outcome": outcome_name
        })

        if outcome_name is None:
            successful_passes += 1
            match_successful_passes += 1

            #menghitung bobot hubungan operan antar pemain
            edge_key = (
                BARCELONA_ID,
                passer_id,
                recipient_id
            )

            edge_weights[edge_key] += 1

            #mencatat pertandingan tempat hubungan tersebut ditemukan
            edge_matches[edge_key].add(MATCH_ID)

    match_summaries.append({
        "match_id": MATCH_ID,
        "match_date": match_info.get("match_date"),
        "home_team": match_info.get("home_team"),
        "away_team": match_info.get("away_team"),
        "total_events": len(events),
        "total_pass_events": match_total_pass,
        "pass_without_passer_or_recipient":
            match_pass_without_recipient,
        "pass_with_recipient":
            match_pass_with_recipient,
        "successful_passes":
            match_successful_passes
    })

    print("    Total event:", len(events))
    print("    Total pass Barcelona:", match_total_pass)
    print("    Pass dengan recipient:", match_pass_with_recipient)
    print("    Operan berhasil:", match_successful_passes)

nodes_export = []
for player in nodes.values():

    nodes_export.append({

        "player_id": player["player_id"],
        "player_name": player["player_name"],
        "team_id": player["team_id"],
        "team_name": player["team_name"],
        "jersey_number": player["jersey_number"],

        "positions": ", ".join(
            sorted(player["positions"])
        )

    })

edges = []
for (team_id, source_id, target_id), weight in edge_weights.items():
    edges.append({
        "team_id": team_id,
        "source": source_id,
        "target": target_id,
        "weight": weight,
        "match_count": len(
            edge_matches[(team_id, source_id, target_id)]
        ),
        "match_ids": ", ".join(
            str(mid) for mid in sorted(
                edge_matches[(team_id, source_id, target_id)]
            )
        )
    })

#ini buat cek kalau hasilnya nol, berarti semua pemain yang terlibat dalam hubungan operan berhasil ditemukan dalam data node
node_ids = set(nodes.keys())
invalid_edges = [
    edge for edge in edges
    if edge["source"] not in node_ids
    or edge["target"] not in node_ids
]

print(
    "Edge dengan pemain yang tidak terdaftar di nodes:",
    len(invalid_edges)
)

def export_csv(filename, data):

    if not data:
        print(f"Tidak ada data untuk {filename}")
        return

    with open(
        OUTPUT_DIR / filename,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=data[0].keys()
        )

        writer.writeheader()
        writer.writerows(data)

export_csv("nodes.csv", nodes_export)
export_csv("passes_raw.csv", passes_raw)
export_csv("edges.csv", edges)
export_csv("match_summary.csv", match_summaries)
export_csv("failed_matches.csv", failed_matches)


print("\n======================================")
print("       HASIL VALIDASI STATSBOMB")
print("======================================")

print(f"Total pertandingan terpilih       : {len(selected_matches)}")
print(f"Total seluruh event                : {total_events}")
print(f"Total event bertipe Pass Barcelona : {total_pass_events}")

print("\n--- VALIDASI DATA OPERAN ---")
print(f"Pass tanpa passer/recipient        : {pass_without_passer_or_recipient}")
print(f"Pass dengan passer dan recipient   : {pass_with_recipient}")

print("\n--- DISTRIBUSI OUTCOME PASS ---")

for outcome, jumlah in outcome_counter.items():

    print(f"{outcome:<35}: {jumlah}")

print("\n--- HASIL PEMBENTUKAN GRAF ---")
print(f"Total node pemain Barcelona        : {len(nodes_export)}")
print(f"Total data passes_raw.csv          : {len(passes_raw)}")
print(f"Total edge unik                    : {len(edges)}")
print(f"Total operan berhasil              : {successful_passes}")

print("\n--- VALIDASI KESESUAIAN DATA ---")

print(
    "Pass events = Pass tanpa passer/recipient + Pass dengan recipient:",
    total_pass_events == (
        pass_without_passer_or_recipient + pass_with_recipient
    )
)

print(
    "Jumlah passes_raw sesuai hasil validasi:",
    len(passes_raw) == pass_with_recipient
)

print(
    "Jumlah operan berhasil sesuai bobot edge:",
    successful_passes == sum(edge_weights.values())
)

print(
    "Jumlah pertandingan sesuai daftar:",
    processed_matches == len(selected_matches)
)

print("\n--- VALIDASI FILE PERTANDINGAN ---")

print(f"Jumlah pertandingan dalam daftar : {len(selected_matches)}")
print(f"Jumlah pertandingan berhasil     : {processed_matches}")
print(f"Jumlah pertandingan gagal        : {len(failed_matches)}")

if failed_matches:
    print("\nDAFTAR FILE YANG PERLU DIPERIKSA:")

    for failed in failed_matches:
        print(f"\nMatch ID : {failed['match_id']}")
        print(f"Masalah  : {failed['problem']}")
        print(f"File     : {failed['files']}")

else:
    print("Semua file pertandingan berhasil diproses.")

print("\n--- FILE HASIL EKSTRAKSI ---")
print("1. nodes.csv")
print("2. passes_raw.csv")
print("3. edges.csv")
print("4. match_summary.csv")
print("\nFile berhasil disimpan di folder:", OUTPUT_DIR)
print("======================================")