import json
import csv
from pathlib import Path
from collections import defaultdict, Counter

MATCH_ID = 15946 #daimbil berdasarkan file json yang ada di folder events. alasan mudah kenapa mengambil 15946 adalah karena pada github file ini letaknya ada di paling atas. 

EVENT_FILE = Path(f"data/events/{MATCH_ID}.json") #mengambil data event/kejadian/pertandingan sesuai match id yg dipilih
LINEUP_FILE = Path(f"data/lineups/{MATCH_ID}.json") #mengambil data lineup/informasi tim  sesuai match id yg dipilih
OUTPUT_DIR = Path("hasil_analisis") #ini buat tempat simpan file hasil csv
OUTPUT_DIR.mkdir(exist_ok=True) #ini pembuatan foldernya

def read_json(path): #ini fungsi buat load json
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

events = read_json(EVENT_FILE) #set variable event
lineups = read_json(LINEUP_FILE) #set variable lineups

nodes = {} #set variable buat simpan kumpulan nodes 
for team in lineups: #untuk setiap tim yang ada di lineup
    team_id = team.get("team_id") #kita set dulu teamid nya dengan mengambil team_id pada tiap tim yang ada di folder lineup/ (key) "team_id" : 217 (value)
    team_name = team.get("team_name") #sama kek team id bedanya ini ambil nama tim

    for player in team.get("lineup", []): #lalu di dalam tiap tim kita ambil data masing2 playernya, untuk nama2 player ini disimpan dalam array pada key lineup 
        player_id = player.get("player_id") #ini mengambil data id player yang ada pada key player id didalam lineup

        if player_id is None: #kalau gaada data player_id nya maka di skip player nya
            continue

        positions = [
            p.get("position") #ini ambil data posisi
            for p in player.get("positions", []) #jadi di dalam data player ada array data "positions" : [ { ntar kita ambil deh "position" : "Left Center Midfield", 
            if p.get("position") #lalu kita set posisinya
        ]

        nodes[player_id] = { #ini mulai buat node player berdasarkan player_id nya, jadi nama node nya itu ya player_id yang dimilikinya
            #nah selanjutnya ini kita set atribut/informasi/data atas player ini. tinggal ambil2 aja dari variabel2 yang sebelumnya udah di buat
            "player_id": player_id, 
            "player_name": player.get("player_name"),
            "team_id": team_id,
            "team_name": team_name,
            "jersey_number": player.get("jersey_number"),
            "positions": ", ".join(dict.fromkeys(positions))
        }

passes_raw = [] #menyimpan seluruh data operan yang memiliki passer dan recipient, baik berhasil maupun gagal
edge_weights = defaultdict(int) #jadi, kalau pemain A mengoper berhasil kepada pemain B sebanyak 4 kali, bobot hubungan A > B menjadi 4.

#menghitung statistik validasi
total_pass_events = 0
pass_without_passer_or_recipient = 0
pass_with_recipient = 0
successful_passes = 0

outcome_counter = Counter()

for event in events: #kalau ini mulai mengolah data event nya. jadi di tiap event ini kita akan cek datanya
    if event.get("type", {}).get("name") != "Pass": #dengan hanya mengambil tipe event Pass saja (operan bola), selain tipe pass ngga kita gunakan
        continue

    total_pass_events += 1

    #ini sama kek diatas kita ambil data player, pass, dst dari key yang ada pada file events/15946json
    player = event.get("player") or {}
    pass_data = event.get("pass") or {} #didalam tiap key events ada array pass
    recipient = pass_data.get("recipient") or {} #nah dari array pass itu kita perlu ambil data di key recipient buat tau target atau player yang dituju/akan mendapatkan lemparan bola
    passer_id = player.get("id")
    recipient_id = recipient.get("id")

    outcome = pass_data.get("outcome") or {} #untuk ini ada di dalam array key pass yang ada di evem tipe "Pass". datanya ada di key "outcome" : { "id" : 9, "name" : "Incomplete" }, nah ini yang jadi acuan buat lihat oh apakah ini operannya berhasil di terima sama recipitient atau ngga (Complete/Incomplete)
    outcome_name = outcome.get("name")
    outcome_counter[outcome_name or "Completed (outcome kosong)"] += 1

    #hanya mengambil operan yang memiliki passer dan recipient
    if passer_id is None or recipient_id is None:
        pass_without_passer_or_recipient += 1
        continue

    pass_with_recipient += 1

    team = event.get("team") or {}
    position = event.get("position") or {}

    #data operan nya dimasukkan kedalam array
    passes_raw.append({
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

    #outcome kosong menandakan operan berhasil. sesuai dengan dokumentasi di doc/StatsBomb Open Data Specification v1.1 halaman 28. "Recorded for all passes that are incomplete for a specific reason or their outcome is unknown. Passes missing an "outcome" are completed passes."
    if outcome_name is None:
        successful_passes += 1
        edge_weights[
            (team.get("id"), passer_id, recipient_id)#bobot hubungan ditambah satu setiap kali ditemukan operan berhasil
        ] += 1

edges = [] #ini mengeset edges, cara membuat hubungannya ini menambahkan setiap tupple dari id team, pemain source, pemain target dan bobot di dalam array edge_weights tadi 
for (team_id, source_id, target_id), weight in edge_weights.items(): 
    edges.append({
        "team_id": team_id,
        "source": source_id,
        "target": target_id,
        "weight": weight
    })

def export_csv(filename, data): #ini fungsi buat export data2 dalam array tadi ke dalam file csv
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


export_csv("nodes.csv", list(nodes.values()))
export_csv("passes_raw.csv", passes_raw)
export_csv("edges.csv", edges)

#output saat dijalanin di terminal
print("\n======================================")
print("       HASIL VALIDASI STATSBOMB")
print("======================================")

print(f"Match ID                         : {MATCH_ID}")
print(f"Total seluruh event              : {len(events)}")
print(f"Total event bertipe Pass         : {total_pass_events}")

print("\n--- VALIDASI DATA OPERAN ---")
print(f"Pass tanpa passer/recipient      : {pass_without_passer_or_recipient}")
print(f"Pass dengan passer dan recipient : {pass_with_recipient}")

print("\n--- DISTRIBUSI OUTCOME PASS ---")
for outcome, jumlah in outcome_counter.items():
    print(f"{outcome:<35}: {jumlah}")

print("\n--- HASIL PEMBENTUKAN GRAF ---")
print(f"Total node                       : {len(nodes)}")
print(f"Total data passes_raw.csv        : {len(passes_raw)}")
print(f"Total edge unik                  : {len(edges)}")
print(f"Total operan berhasil            : {successful_passes}")

print("\n--- VALIDASI KESESUAIAN DATA ---")
print(
    "Pass events = Pass tanpa passer/recipient + Pass dengan recipient:",
    total_pass_events == (
        pass_without_passer_or_recipient + pass_with_recipient
    )
)
print(
    "Jumlah passes_raw sesuai hasil validasi:", len(passes_raw) == pass_with_recipient
)
print(
    "Jumlah operan berhasil sesuai bobot edge:", successful_passes == sum(edge_weights.values())
)
print("\nFile berhasil disimpan di folder:", OUTPUT_DIR)
print("======================================")
