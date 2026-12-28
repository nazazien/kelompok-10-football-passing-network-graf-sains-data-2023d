# FC Barcelona Passing Network Link Prediction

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
   Membangun graf historis berdasarkan pertandingan sebelumnya dari pertandingan target untuk menghindari kebocoran informasi (*data leakage*).

4. **Link Prediction**  
   Membandingkan dua metode:
   - **GraphSAGE:** menggunakan agregasi informasi dari tetangga node untuk menghasilkan representasi pemain dan memprediksi hubungan passing.
   - **Node2Vec:** menggunakan random walk dan Skip-Gram untuk mempelajari representasi node dalam jaringan.

5. **Evaluasi Model**  
   Evaluasi dilakukan menggunakan ROC-AUC, Average Precision, Precision, Recall, dan F1-Score. Eksperimen menggunakan lima random seed untuk memperoleh rata-rata dan standar deviasi hasil pengujian.

## 3. Dataset

Sumber data: [StatsBomb Open Data](https://github.com/statsbomb/open-data)

Dataset yang digunakan mencakup:
- 20 pertandingan FC Barcelona pada La Liga 2018/2019.
- Data event pertandingan.
- Data lineup pemain.
- Event successful pass sebagai dasar pembentukan hubungan passing.

Hasil pengolahan data menghasilkan:
- 28 global player nodes.
- 12.665 successful passes.
- 354 unique directed edges pada jaringan agregat.

## 4. Struktur Repository

```text
kelompok-10-football-passing-network-graf-sains-data-2023d/
│
├── data/
│   ├── events/                  # Data event pertandingan
│   ├── lineups/                 # Data lineup pemain
│   ├── matches/                 # Data pertandingan
│   └── competitions.json        # Informasi kompetisi
│
├── hasil_analisis/
│   ├── edges.csv                # Hubungan passing antar pemain
│   ├── nodes.csv                # Informasi node pemain
│   ├── passes_raw.csv           # Data passing hasil ekstraksi
│   ├── match_summary.csv        # Ringkasan data pertandingan
│   └── sample_*.csv             # Sampel data
│
├── hasil_penelitian/
│   ├── candidate_pairs.csv
│   ├── ena_centrality.csv
│   ├── graphsage_best_seed_*.pt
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
│   └── ...                       # Hasil analisis dan visualisasi lainnya
│
├── kode percobaan/
│   ├── analisis_dataset.ipynb
│   ├── eda_graf.ipynb
│   ├── passing_network.ipynb
│   └── passing_network_fcbarcelona-comparever.ipynb
│
├── download_20matches.py
├── export_20eventstatsbomb.py
├── export_statsbomb.py
├── selected_matches.json
├── passing_network_fcbarcelona-fix.ipynb
├── README.md
│
└── graphsage_test_per_seed.csv
    graphsage_test_summary.csv
```

## 5. Pembagian Data Temporal

Data dibagi berdasarkan urutan kronologis pertandingan:

| Pembagian | Jumlah Pertandingan | Target |
|---|---:|---|
| Training | 11 | Pertandingan ke-2 sampai ke-12 |
| Validation | 4 | Pertandingan ke-13 sampai ke-16 |
| Testing | 4 | Pertandingan ke-17 sampai ke-20 |

Pertandingan pertama digunakan sebagai konteks historis awal. Graf untuk setiap pertandingan target hanya dibangun menggunakan pertandingan yang berlangsung sebelumnya.

## 6. Hasil Penelitian

Hasil evaluasi akhir menggunakan lima random seed menunjukkan bahwa GraphSAGE memperoleh nilai rata-rata lebih tinggi dibandingkan Node2Vec pada seluruh metrik pengujian.

| Metric | GraphSAGE | Node2Vec |
|---|---:|---:|
| ROC-AUC | 0.8355 ± 0.0077 | 0.7894 ± 0.0142 |
| Average Precision | 0.7264 ± 0.0114 | 0.6319 ± 0.0289 |
| Precision | 0.6341 ± 0.0234 | 0.6316 ± 0.0093 |
| Recall | 0.8924 ± 0.0481 | 0.8172 ± 0.0404 |
| F1-Score | 0.7402 ± 0.0022 | 0.7122 ± 0.0172 |

Berdasarkan hasil tersebut, GraphSAGE menunjukkan kinerja lebih baik dalam eksperimen link prediction passing network FC Barcelona dengan konfigurasi dan pembagian data yang digunakan.

## 7. Cara Menjalankan

1. Clone repository:

```bash
git clone https://github.com/USERNAME/kelompok-10-football-passing-network-graf-sains-data-2023d.git
```

2. Masuk ke direktori proyek:

```bash
cd kelompok-10-football-passing-network-graf-sains-data-2023d
```

3. Siapkan lingkungan Python dan instal library yang dibutuhkan oleh notebook.

4. Pastikan folder `data/` tersedia dan berisi data pertandingan, event, serta lineup yang digunakan dalam penelitian.

5. Buka notebook utama:

```text
passing_network_fcbarcelona-fix.ipynb
```

6. Jalankan setiap sel notebook secara berurutan untuk melakukan pengolahan data, analisis jaringan, konstruksi graf temporal, pelatihan model, evaluasi, dan visualisasi.

**Catatan:** Proses pelatihan model dapat membutuhkan waktu bergantung pada spesifikasi perangkat yang digunakan.

### File Hasil Penelitian

Beberapa file hasil analisis dan evaluasi yang dapat dilihat lebih lanjut:

- `ena_centrality.csv` – Hasil analisis centrality untuk melihat peran pemain dalam jaringan passing.
- `top_10_passing_pairs.csv` – Sepuluh pasangan pemain dengan frekuensi passing tertinggi.
- `heatmap_passing_network.png` – Visualisasi intensitas hubungan passing antar pemain.
- `graphsage_node2vec_comparison.png` – Visualisasi perbandingan performa GraphSAGE dan Node2Vec.
- `graphsage_test_summary.csv` dan `node2vec_test_summary.csv` – Ringkasan hasil evaluasi akhir masing-masing model.

## 8. Teknologi yang Digunakan

- Python
- Pandas
- NumPy
- Matplotlib
- NetworkX
- PyTorch
- Jupyter Notebook
- Scikit-learn

## 9. Tim Peneliti

Kelompok 10 – Sains Data 2023D  
Program Studi S1 Sains Data  
Universitas Negeri Surabaya 

---

**Sumber Data:** [StatsBomb Open Data](https://github.com/statsbomb/open-data)