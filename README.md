# Prediksi Hubungan Operan Antar Pemain pada Pertandingan Berikutnya dalam Passing Network FC Barcelona Menggunakan GraphSAGE dan Node2Vec

Repository ini berisi implementasi proyek Ujian Akhir Semester (UAS) mata kuliah Graf Sains Data yang membahas analisis jaringan umpan (*passing network*) dan prediksi hubungan umpan (*link prediction*) pada tim FC Barcelona menggunakan pendekatan GraphSAGE dan Node2Vec.

## 1. Deskripsi Proyek

Penelitian ini bertujuan menganalisis pola hubungan umpan antar pemain FC Barcelona serta membandingkan kinerja dua metode pembelajaran graf, yaitu GraphSAGE dan Node2Vec, dalam memprediksi hubungan passing.

Penelitian menggunakan data pertandingan FC Barcelona pada kompetisi La Liga musim 2018/2019. Sebanyak 20 pertandingan dipilih secara kronologis untuk membangun jaringan passing dan melakukan evaluasi prediksi berbasis waktu (*temporal link prediction*).

## 2. Metode Penelitian

Tahapan penelitian meliputi:

1. **Pengumpulan dan Pengolahan Data**

   Menggunakan data pertandingan, event, dan lineup pemain dari StatsBomb Open Data. Event passing diolah menjadi hubungan berarah dari pemain pengumpan (*passer*) menuju pemain penerima (*recipient*).

2. **Exploratory Network Analysis (ENA)**

   Melakukan analisis karakteristik jaringan passing, termasuk jumlah node, edge, density, sparsity, degree, strength, betweenness centrality, dan PageRank.

3. **Temporal Graph Construction**

   Membangun graf historis berdasarkan tiga pertandingan sebelumnya dari setiap pertandingan target untuk menghindari kebocoran informasi (*data leakage*).

4. **Link Prediction**

   Membandingkan dua metode:
   - **GraphSAGE:** menggunakan agregasi informasi dari tetangga node untuk menghasilkan representasi pemain dan memprediksi hubungan passing.
   - **Node2Vec:** menggunakan random walk dan Skip-Gram untuk mempelajari representasi node dalam jaringan.

5. **Evaluasi Model**

   Evaluasi dilakukan menggunakan ROC-AUC, Average Precision, Precision, Recall, dan F1-Score. Eksperimen menggunakan lima random seed (0–4) untuk memperoleh rata-rata dan standar deviasi hasil pengujian.

## 3. Dataset

**Sumber data:** [StatsBomb Open Data](https://github.com/statsbomb/open-data)

Dataset yang digunakan mencakup:
- 20 pertandingan FC Barcelona pada La Liga 2018/2019.
- Data event pertandingan.
- Data lineup pemain.
- Event successful pass sebagai dasar pembentukan hubungan passing.

Hasil pengolahan data menghasilkan:

| Komponen | Jumlah |
|---|---:|
| Pertandingan | 20 |
| Global player nodes | 28 |
| Valid passes | 13.683 |
| Successful passes | 12.665 |
| Unique directed edges | 354 |
| Pemain aktif dalam jaringan agregat | 21 |

Jaringan agregat menggunakan 28 pemain sebagai keseluruhan node, sedangkan analisis jaringan pemain aktif menggunakan 21 node yang memiliki hubungan operan.

## 4. Struktur Repository

```text
kelompok-10-football-passing-network-graf-sains-data-2023d/
│
├── data/
│   ├── events/                         # Data event pertandingan
│   ├── lineups/                        # Data lineup pemain
│   ├── matches/                        # Data pertandingan
│   └── competitions.json               # Informasi kompetisi
│
├── dokumen laporan/
│   ├── Kelompok 10 - GSD_Proposal rev.docx
│   ├── Kelompok 10 - GSD_Proposal rev.pdf
│   ├── Kelompok 10 - GSD_Template-Kemajuan.docx
│   ├── Kelompok 10 - GSD_Template-Kemajuan.pdf
│   ├── Kelompok 10 - GSD_Template-Laporan.docx
│   └── Kelompok 10 - GSD_Template-Laporan.pdf
│
├── hasil_analisis/
│   ├── edges.csv                       # Hubungan passing antar pemain
│   ├── nodes.csv                       # Informasi node pemain
│   ├── passes_raw.csv                  # Data passing hasil ekstraksi
│   ├── match_summary.csv               # Ringkasan data pertandingan
│   ├── sample_edges.csv
│   ├── sample_nodes.csv
│   └── sample_passes_raw.csv
│
├── hasil_penelitian/
│   ├── per_match/                      # Visualisasi passing network per pertandingan
│   ├── candidate_pairs.csv
│   ├── ena_centrality.csv
│   ├── graphsage_best_seed_*.pt        # Checkpoint GraphSAGE
│   ├── graphsage_experiment_results.csv
│   ├── graphsage_learning_rate_comparison.csv
│   ├── graphsage_test_per_seed.csv
│   ├── graphsage_test_summary.csv
│   ├── node2vec_test_per_seed.csv
│   ├── node2vec_test_summary.csv
│   ├── graphsage_node2vec_comparison.csv
│   ├── temporal_graph_summary.csv
│   ├── temporal_node_features.csv
│   ├── temporal_split_validation.csv
│   ├── heatmap_passing_network.png
│   ├── graphsage_node2vec_comparison.png
│   └── ...                             # Hasil analisis dan visualisasi lainnya
│
├── kode percobaan/                     # Notebook eksperimen sebelumnya
│
├── download_20matches.py
├── export_20eventstatsbomb.py
├── export_statsbomb.py
├── selected_matches.json
│
├── graf_link_pred.ipynb
├── passing_network_fcbarcelona-fix.ipynb
├── passing_network_fcbarcelona_revisi2.ipynb
│
├── graphsage_test_per_seed.csv
├── graphsage_test_summary.csv
│
└── README.md
```

## 5. Pembagian Data Temporal

Data dibagi berdasarkan urutan kronologis pertandingan menggunakan pendekatan *expanding-window temporal split*.

| Pembagian | Jumlah Pertandingan Target | Target Pertandingan |
|---|---:|---|
| Training | 9 | Pertandingan ke-4 sampai ke-12 |
| Validation | 4 | Pertandingan ke-13 sampai ke-16 |
| Testing | 4 | Pertandingan ke-17 sampai ke-20 |
| **Total** | **17** | **Pertandingan ke-4 sampai ke-20** |

Tiga pertandingan pertama digunakan sebagai konteks historis awal.

Setiap pertandingan target menggunakan tiga pertandingan sebelumnya sebagai graf historis. Dengan demikian, graf yang digunakan dalam proses prediksi hanya memuat informasi dari pertandingan yang telah berlangsung sebelum pertandingan target.

Setiap pertandingan menghasilkan 306 kandidat pasangan pemain yang dievaluasi berdasarkan hubungan passing aktual.

## 6. Hasil Penelitian

Evaluasi akhir dilakukan menggunakan lima random seed (0–4). Hasil pengujian menunjukkan bahwa GraphSAGE dan Node2Vec memiliki keunggulan pada metrik evaluasi yang berbeda.

### Perbandingan Kinerja Model

| Metrik | GraphSAGE | Node2Vec |
|---|---:|---:|
| ROC-AUC | **0.7719 ± 0.0283** | 0.7368 ± 0.0150 |
| Average Precision | **0.6781 ± 0.0145** | 0.5866 ± 0.0095 |
| Precision | 0.5746 ± 0.0224 | **0.5847 ± 0.0107** |
| Recall | 0.8368 ± 0.0797 | **0.8844 ± 0.0099** |
| F1-Score | 0.6795 ± 0.0252 | **0.7040 ± 0.0094** |

*Nilai ditampilkan dalam format rata-rata ± standar deviasi dari lima eksperimen.*

### Interpretasi Hasil

Berdasarkan hasil pengujian, GraphSAGE memperoleh nilai ROC-AUC sebesar 0.7719 dan Average Precision sebesar 0.6781. Kedua nilai tersebut lebih tinggi dibandingkan Node2Vec yang memperoleh ROC-AUC sebesar 0.7368 dan Average Precision sebesar 0.5866.

Hasil ini menunjukkan bahwa GraphSAGE memiliki kemampuan diskriminasi dan pemeringkatan probabilitas yang lebih baik dalam mengidentifikasi pasangan pemain yang memiliki hubungan operan.

Di sisi lain, Node2Vec memperoleh nilai Precision sebesar 0.5847, Recall sebesar 0.8844, dan F1-Score sebesar 0.7040. Hasil tersebut lebih tinggi dibandingkan GraphSAGE pada ketiga metrik klasifikasi tersebut.

Secara keseluruhan, GraphSAGE lebih unggul dalam aspek pemeringkatan hubungan operan, sedangkan Node2Vec menunjukkan performa klasifikasi yang lebih baik berdasarkan threshold yang ditentukan melalui data validation.

### Visualisasi Hasil

Beberapa visualisasi yang dihasilkan dalam penelitian ini meliputi:

- `heatmap_passing_network.png` – Visualisasi frekuensi operan antar pemain.
- `passing_network_football_pitch.png` – Visualisasi jaringan passing pada lapangan sepak bola.
- `graphsage_training_curves.png` – Kurva training dan validation GraphSAGE.
- `node2vec_training_curves.png` – Kurva training Node2Vec.
- `graphsage_node2vec_comparison.png` – Visualisasi perbandingan performa kedua model.
- `prediksi_match_17.png` sampai `prediksi_match_20.png` – Visualisasi hasil prediksi hubungan operan pada pertandingan testing.
- Folder `per_match/` – Visualisasi passing network pada masing-masing pertandingan.

## 7. Cara Menjalankan

1. Clone repository:

```bash
git clone https://github.com/nazazien/kelompok-10-football-passing-network-graf-sains-data-2023d.git
```

2. Masuk ke direktori proyek:

```bash
cd kelompok-10-football-passing-network-graf-sains-data-2023d
```

3. Siapkan lingkungan Python dan instal library yang dibutuhkan:

```bash
pip install pandas numpy matplotlib networkx torch scikit-learn jupyter
```

4. Pastikan folder `data/` tersedia dan berisi data pertandingan, event, serta lineup yang digunakan dalam penelitian.

5. Buka notebook utama:

```text
passing_network_fcbarcelona_revisi2.ipynb
```

6. Jalankan setiap cell notebook secara berurutan untuk melakukan pengolahan data, analisis jaringan, konstruksi graf temporal, pelatihan model, evaluasi, dan visualisasi.

**Catatan:** Proses pelatihan model dapat membutuhkan waktu bergantung pada spesifikasi perangkat yang digunakan. Eksperimen penelitian ini dijalankan menggunakan CPU.

## 8. Teknologi yang Digunakan

- Python
- Pandas
- NumPy
- Matplotlib
- NetworkX
- PyTorch
- Scikit-learn
- Jupyter Notebook

## 9. Tim Peneliti

**Kelompok 10 – Sains Data 2023D**

1. Naza Sulthoniyah Wahda (23031554026)
2. Shofwa Aulia Mursyidah (23031554081)
3. Irgieta Villa Cantika (23031554107)
4. Salsabilla Indah Rahmawati (23031554193)

Program Studi S1 Sains Data  
Universitas Negeri Surabaya

---

**Sumber Data:** [StatsBomb Open Data](https://github.com/statsbomb/open-data)