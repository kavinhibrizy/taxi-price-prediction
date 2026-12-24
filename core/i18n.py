"""Centralized English / Indonesian translation system for NYC FARE DESK.

Every visible UI string (navigation, titles, buttons, captions, tooltips,
badges, chart labels, warnings, errors, empty states, and download labels)
must be sourced through ``t(key)``. Technical identifiers such as column
names and metric acronyms remain untranslated by design.
"""

from __future__ import annotations

from typing import Any

from config.settings import DEFAULT_LANG, SUPPORTED_LANGS

TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        # Brand & Header
        "app_title": "NYC FARE DESK",
        "app_subtitle": "New York Taxi Fare Intelligence",
        "app_tagline": "Understanding the economics of every NYC taxi trip.",
        "meta_model_label": "MODEL",
        "meta_dataset_label": "DATASET",
        "meta_timezone_label": "CLOCK",
        "meta_phase_label": "PHASE",
        "meta_phase_value": "1 / FOUNDATION",
        "lang_label": "Language",
        "lang_switch_help": "Switch the entire interface between English and Bahasa Indonesia without reloading Spark.",
        "lang_en_short": "EN",
        "lang_id_short": "ID",

        # Top Navigation
        "nav_live_predictor": "Live Fare Predictor",
        "nav_route_analysis": "Route & Fare Analysis",
        "nav_model_explorer": "Model & Data Explorer",
        "nav_model_audit": "Model Audit & Comparison",
        "nav_aria_label": "Primary navigation",

        # Shared Badges & Status
        "badge_phase_shell": "Phase 1 Layout Preview",
        "badge_illustrative": "Illustrative Placeholder",
        "badge_metadata_only": "Audit Metadata Only",
        "badge_planned": "Pending Phase {phase}",
        "badge_pending_model": "Awaiting Model Integration",
        "reliability_label": "MODEL RELIABILITY",
        "reliability_supported": "Supported Scenario",
        "reliability_limited": "Limited Model Support",
        "reliability_out_of_domain": "Out of Domain",
        "reliability_awaiting": "Pending Evaluation",

        # Common UI Labels & Actions
        "pickup": "Pickup Location",
        "dropoff": "Dropoff Location",
        "passengers": "Passenger Count",
        "departure_date": "Departure Date",
        "departure_time": "Departure Time",
        "selected_model": "Selected Model",
        "calculate_fare": "Calculate Fare",
        "swap_route": "Swap",
        "clear_route": "Clear",
        "download_csv": "Download CSV",
        "download_report": "Download Summary",
        "approximate_distance": "Approximate straight-line distance",
        "predicted_fare": "Predicted Fare",
        "historical_estimate": "Simplified Historical TLC Estimate",
        "empty_state_title": "No active trip selected",
        "empty_state_desc": "Select a pickup and dropoff location on the map or choose a preset route once Phase 2 is enabled.",
        "loading_state": "Preparing analytical view...",
        "error_generic": "An unexpected display error occurred. Please check configuration and reload.",
        "error_missing_view": "Requested view could not be loaded.",
        "warning_no_inference": "Phase 1 foundation shell only: map interaction, live Spark inference, TLC fare calculation, and interactive charts are intentionally disabled until later phases.",
        "warning_timezone": "Dashboard inference uses UTC wall-clock. The original pyspark.ipynb omitted spark.sql.session.timeZone=UTC, shifting raw timestamps by +7h (WIB).",
        "warning_no_xgb_live": "XGBoost live prediction is strictly disabled until a trained artifact and verified 40-feature pipeline are wired. Displayed RMSE/MAE/R² values are audited holdout metadata only.",
        "warning_reproduced_model": "Original trained binaries from pyspark.ipynb were never saved to disk. Option A will reproduce Random Forest and GBT models explicitly labeled as reproduced artifacts.",
        "tooltip_straight_line": "Equirectangular straight-line distance (R = 3959 mi) matching the original notebook formula. Not a road-routing distance or ETA.",

        # Preset Route Labels
        "preset_times_sq_jfk": "Times Square -> JFK",
        "preset_wallst_midtown": "Wall Street -> Midtown",
        "preset_brooklyn_lga": "Brooklyn -> LaGuardia",
        "preset_soho_ues": "Late-Night SoHo -> Upper East Side",

        # View 01 — Live Fare Predictor
        "v1_kicker": "View 01 · Map-First Workspace",
        "v1_title": "Live Fare Predictor",
        "v1_subtitle": "Estimate a historical 2009–2015 NYC Yellow Cab trip with transparent model reliability checks.",
        "v1_map_title": "Interactive NYC Map Canvas",
        "v1_map_caption": "Folium + streamlit-folium click-to-pin workspace (enabled in Phase 2)",
        "v1_map_placeholder_title": "Map Interaction Slot — Pending Phase 2",
        "v1_map_placeholder_desc": "Will render an interactive New York City map with Cab Yellow pickup pin, Asphalt dropoff pin, straight-line route connector, popup coordinates, Swap, Clear, and four verified preset routes.",
        "v1_result_title": "Fare Estimate",
        "v1_result_placeholder_note": "No prediction computed in Phase 1. Placeholder readout shown strictly to validate typography and panel hierarchy.",
        "v1_result_model_meta": "GBT · PySpark MLlib (1.0-reproduced)",
        "v1_params_title": "Trip Parameters",
        "v1_params_caption": "Compact parameter strip controlling inference and historical policy inputs (interactive in Phases 2–4)",
        "v1_param_passengers_ph": "1–6 passengers",
        "v1_param_date_ph": "2009-01-01 – 2015-06-30",
        "v1_param_time_ph": "00:00 – 23:00 (UTC)",
        "v1_param_model_ph": "GBT / Random Forest",
        "v1_compare_title": "ML Prediction vs. Rule Estimate",
        "v1_compare_desc": "In Phase 4, this panel displays the independent ML model prediction alongside the Simplified Historical TLC Estimate without mixing the two systems.",
        "v1_reliability_desc": "In Phase 4, displays one of three evidence-based reliability tiers (Supported Scenario, Limited Model Support, Out of Domain) based on actual training percentiles and JFK/target-range checks.",
        "v1_whatif_title": "Quick What-If Preview",
        "v1_whatif_desc": "Time-of-day scrubber (0–23), weekday/weekend toggle, and pre-/post-Sept 4, 2012 historical policy selector connect in Phase 5.",

        # View 02 — Route & Fare Analysis
        "v2_kicker": "View 02 · Policy & Decomposition",
        "v2_title": "Route & Fare Analysis",
        "v2_subtitle": "Compare independent ML predictions against simplified historical 2009–2015 NYC TLC fare policy assumptions.",
        "v2_breakdown_title": "Editorial Fare Breakdown",
        "v2_breakdown_caption": "ML prediction and rule-based historical estimate remain strictly separated (calculator enabled in Phase 4)",
        "v2_policy_title": "Historical Fare Policy Reference",
        "v2_policy_period_pre": "Pre-Sep 4, 2012",
        "v2_policy_period_post": "Post-Sep 4, 2012",
        "v2_period_pre_dates": "Jan 1, 2009 – Sep 3, 2012",
        "v2_period_post_dates": "Sep 4, 2012 – Jun 30, 2015",
        "v2_comp_initial": "Initial charge",
        "v2_comp_distance": "Metered distance rate",
        "v2_comp_jfk": "JFK–Manhattan flat fare",
        "v2_comp_overnight": "Overnight surcharge (20:00–06:00)",
        "v2_comp_rush": "Weekday rush-hour surcharge (16:00–20:00)",
        "v2_comp_mta": "MTA State surcharge (verified note)",
        "v2_comp_improvement": "Improvement surcharge (from Jan 1, 2015)",
        "v2_policy_note": "Slow-traffic wait-time charges, tolls, tips, and holiday exceptions are excluded without duration data; output will be labeled Simplified Historical TLC Estimate.",
        "v2_scrubber_title": "What-If Time & Policy Scrubber",
        "v2_scrubber_desc": "Interactive hour slider (0–23), weekday/weekend toggle, and Pre-2012 / Post-2012 era selector. Note: Pre-/Post-2012 changes only the TLC rule estimate because the original 10-feature model has no year feature.",
        "v2_comparator_title": "Scenario A / B Comparator",
        "v2_comparator_desc": "Side-by-side comparison for two trip configurations (route, passengers, date, time, model) will be activated in Phase 5.",
        "v2_scenario_a": "Scenario A",
        "v2_scenario_b": "Scenario B",

        # View 03 — Model & Data Explorer
        "v3_kicker": "View 03 · Dataset & Diagnostics",
        "v3_title": "Model & Data Explorer",
        "v3_subtitle": "Explore verified Kaggle trip distributions, the exact 10-feature original schema, and separate model feature importances.",
        "v3_dataset_title": "Dataset & Cleaning Profile",
        "v3_dataset_desc": "Interactive Plotly charts from the verified dataset will be connected in Phase 5 without collecting full raw Spark DataFrames into memory.",
        "v3_chart_slot_title": "Interactive Plotly Chart Grid — Pending Phase 5",
        "v3_chart_slot_desc": "Planned views: fare distribution, distance distribution, pickup hour profile, spatial pickup density, distance vs. fare scatter, correlation heatmap, separate RF/GBT feature importances, weekday-hour matrix, and pre/post Sept 2012 fare shift.",
        "v3_chart_fare_dist": "Fare Amount Distribution (USD)",
        "v3_chart_dist_hist": "Trip Distance Distribution (miles)",
        "v3_chart_hour_profile": "Pickup Volume by Hour (UTC)",
        "v3_chart_axis_fare": "Fare Amount (USD)",
        "v3_chart_axis_distance": "Distance (miles)",
        "v3_chart_axis_count": "Trip Count",
        "v3_schema_title": "Original 10-Feature Model Schema (Verified)",
        "v3_schema_caption": "Exact input ordering preserved from pyspark.ipynb (Cells 30 & 33)",
        "v3_col_order": "#",
        "v3_col_feature": "Feature Name",
        "v3_col_type": "Type",
        "v3_col_range": "Valid Range",
        "v3_col_role": "Role",
        "v3_role_coord": "Spatial coordinate",
        "v3_role_pax": "Passenger count",
        "v3_role_dist": "Equirectangular distance (R=3959 mi)",
        "v3_role_time": "Temporal component (UTC in app)",
        "v3_importance_title": "Feature Importance Comparison",
        "v3_importance_desc": "Random Forest and GBT feature importances will be plotted separately in Phase 5 (never averaged without methodological justification).",

        # View 04 — Model Audit & Comparison
        "v4_kicker": "View 04 · Transparency & Evaluation Context",
        "v4_title": "Model Audit & Comparison",
        "v4_subtitle": "Compare verified metrics strictly alongside their training population, target filtering, and evaluation split context.",
        "v4_table_title": "Registered Models & Verified Evaluation Context",
        "v4_table_caption": "Metrics from different populations and evaluation splits must not be ranked as a single apples-to-apples leaderboard.",
        "v4_col_model": "Model",
        "v4_col_framework": "Framework",
        "v4_col_status": "Live Status",
        "v4_col_eval": "Evaluation Split",
        "v4_col_rmse": "RMSE",
        "v4_col_mae": "MAE",
        "v4_col_r2": "R²",
        "v4_col_coverage": "Target Coverage",
        "v4_col_airport": "Airport Support",
        "v4_eval_in_sample": "In-sample",
        "v4_eval_holdout": "Holdout (7,174)",
        "v4_status_planned": "Phase 3 (Repro.)",
        "v4_status_metadata": "Metadata Only",
        "v4_airport_limited": "Limited (≤$22.25)",
        "v4_airport_included": "Included (caveats)",
        "v4_limitations_title": "Verified Audit Discrepancies & Limitations",
        "v4_lim_1": "Evaluation leakage in original pyspark.ipynb: RF (2.2794) and GBT (2.1684) were scored on train_data_sampled, so reported metrics are in-sample training errors.",
        "v4_lim_2": "Dataset mismatch in original notebook: Cells switched from 55,423,856 rows to 1,048,575 rows (Excel truncation limit); 10% sample = 95,942 rows.",
        "v4_lim_3": "IQR target filter [-$3.75, $22.25] retained negative fares while dropping legitimate airport flat-rate and long-distance trips.",
        "v4_lim_4": "Timezone discrepancy: original notebook omitted spark.sql.session.timeZone=UTC, shifting raw UTC timestamps by +7h (WIB). New dashboard inference uses UTC.",
        "v4_lim_5": "XGBoost metrics (RMSE 4.0884, MAE 1.7655, R² 0.8133) come from a wider $2.50–$250.00 holdout population and are NOT directly comparable to IQR-filtered in-sample numbers.",
        "v4_deployment_title": "Runtime & Artifact Notes",
        "v4_deployment_desc": "Original notebook did not persist trained binaries. Option A will train reproduced RF & GBT models in a separate script and evaluate safe Windows persistence (winutils.exe is not installed locally).",

        # Footer
        "footer_left": "NYC FARE DESK · Big Data & AI Midterm · Calvin Nathaniel Melciades & Kavin Hibrizy Pradipto Eska",
        "footer_right": "Dataset: Kaggle NYC Taxi Fare Prediction (2009–2015) · Phase 1 Foundation",
    },
    "id": {
        # Brand & Header
        "app_title": "NYC FARE DESK",
        "app_subtitle": "Intelijen Tarif Taksi New York",
        "app_tagline": "Memahami ekonomi di balik setiap perjalanan taksi NYC.",
        "meta_model_label": "MODEL",
        "meta_dataset_label": "DATASET",
        "meta_timezone_label": "WAKTU",
        "meta_phase_label": "FASE",
        "meta_phase_value": "1 / FONDASI",
        "lang_label": "Bahasa",
        "lang_switch_help": "Ubah seluruh antarmuka antara Bahasa Inggris dan Bahasa Indonesia tanpa memuat ulang Spark.",
        "lang_en_short": "EN",
        "lang_id_short": "ID",

        # Top Navigation
        "nav_live_predictor": "Prediksi Tarif Langsung",
        "nav_route_analysis": "Analisis Rute & Tarif",
        "nav_model_explorer": "Eksplorasi Model & Data",
        "nav_model_audit": "Audit & Perbandingan Model",
        "nav_aria_label": "Navigasi utama",

        # Shared Badges & Status
        "badge_phase_shell": "Pratinjau Tata Letak Fase 1",
        "badge_illustrative": "Placeholder Ilustratif",
        "badge_metadata_only": "Metadata Audit Saja",
        "badge_planned": "Menunggu Fase {phase}",
        "badge_pending_model": "Menunggu Integrasi Model",
        "reliability_label": "KEANDALAN MODEL",
        "reliability_supported": "Skenario Didukung",
        "reliability_limited": "Dukungan Model Terbatas",
        "reliability_out_of_domain": "Di Luar Domain",
        "reliability_awaiting": "Menunggu Evaluasi",

        # Common UI Labels & Actions
        "pickup": "Lokasi Penjemputan",
        "dropoff": "Lokasi Tujuan",
        "passengers": "Jumlah Penumpang",
        "departure_date": "Tanggal Keberangkatan",
        "departure_time": "Waktu Keberangkatan",
        "selected_model": "Model Terpilih",
        "calculate_fare": "Hitung Tarif",
        "swap_route": "Tukar",
        "clear_route": "Bersihkan",
        "download_csv": "Unduh CSV",
        "download_report": "Unduh Ringkasan",
        "approximate_distance": "Perkiraan jarak garis lurus",
        "predicted_fare": "Prediksi Tarif",
        "historical_estimate": "Estimasi Historis TLC yang Disederhanakan",
        "empty_state_title": "Belum ada rute aktif yang dipilih",
        "empty_state_desc": "Pilih titik penjemputan dan tujuan di peta atau pilih rute preset setelah Fase 2 diaktifkan.",
        "loading_state": "Menyiapkan tampilan analitik...",
        "error_generic": "Terjadi kesalahan tampilan tak terduga. Silakan periksa konfigurasi dan muat ulang.",
        "error_missing_view": "Halaman yang diminta tidak dapat dimuat.",
        "warning_no_inference": "Khusus fondasi Fase 1: interaksi peta, inferensi Spark langsung, kalkulator tarif TLC, dan grafik interaktif sengaja dinonaktifkan hingga fase berikutnya.",
        "warning_timezone": "Inferensi dashboard menggunakan waktu UTC. Notebook awal pyspark.ipynb tidak mengatur spark.sql.session.timeZone=UTC sehingga timestamp bergeser +7 jam (WIB).",
        "warning_no_xgb_live": "Prediksi langsung XGBoost sengaja dinonaktifkan hingga artefak terlatih dan pipeline 40 fitur terverifikasi terpasang. Nilai RMSE/MAE/R² yang ditampilkan hanyalah metadata audit holdout.",
        "warning_reproduced_model": "Artefak biner model asli dari pyspark.ipynb tidak pernah disimpan ke disk. Opsi A akan melatih ulang Random Forest dan GBT yang diberi label eksplisit sebagai model reproduksi.",
        "tooltip_straight_line": "Jarak garis lurus Equirectangular (R = 3959 mil) sesuai rumus notebook awal. Bukan jarak rute jalan atau ETA.",

        # Preset Route Labels
        "preset_times_sq_jfk": "Times Square -> JFK",
        "preset_wallst_midtown": "Wall Street -> Midtown",
        "preset_brooklyn_lga": "Brooklyn -> LaGuardia",
        "preset_soho_ues": "Malam SoHo -> Upper East Side",

        # View 01 — Live Fare Predictor
        "v1_kicker": "Tampilan 01 · Ruang Kerja Berbasis Peta",
        "v1_title": "Prediksi Tarif Langsung",
        "v1_subtitle": "Estimasi perjalanan historis NYC Yellow Cab 2009–2015 dengan pemeriksaan keandalan model yang transparan.",
        "v1_map_title": "Kanvas Peta NYC Interaktif",
        "v1_map_caption": "Ruang kerja Folium + streamlit-folium klik-untuk-pin (aktif pada Fase 2)",
        "v1_map_placeholder_title": "Slot Interaksi Peta — Menunggu Fase 2",
        "v1_map_placeholder_desc": "Akan menampilkan peta interaktif New York City dengan pin penjemputan Cab Yellow, pin tujuan Asphalt, garis rute lurus, popup koordinat, tombol Tukar, Bersihkan, dan empat rute preset terverifikasi.",
        "v1_result_title": "Estimasi Tarif",
        "v1_result_placeholder_note": "Tidak ada prediksi dihitung pada Fase 1. Angka placeholder ditampilkan semata untuk menguji tipografi dan hierarki panel.",
        "v1_result_model_meta": "GBT · PySpark MLlib (1.0-reproduced)",
        "v1_params_title": "Parameter Perjalanan",
        "v1_params_caption": "Ringkasan parameter ringkas untuk input inferensi dan kebijakan tarif historis (interaktif pada Fase 2–4)",
        "v1_param_passengers_ph": "1–6 penumpang",
        "v1_param_date_ph": "2009-01-01 – 2015-06-30",
        "v1_param_time_ph": "00:00 – 23:00 (UTC)",
        "v1_param_model_ph": "GBT / Random Forest",
        "v1_compare_title": "Prediksi ML vs. Estimasi Aturan",
        "v1_compare_desc": "Pada Fase 4, panel ini menampilkan prediksi model ML secara terpisah berdampingan dengan Estimasi Historis TLC yang Disederhanakan tanpa mencampur kedua sistem.",
        "v1_reliability_desc": "Pada Fase 4, menampilkan satu dari tiga tingkat keandalan berbasis bukti (Skenario Didukung, Dukungan Model Terbatas, Di Luar Domain) berdasarkan persentil data latih dan pemeriksaan JFK/rentang target.",
        "v1_whatif_title": "Pratinjau Simulasi Cepat",
        "v1_whatif_desc": "Penggeser jam keberangkatan (0–23), pilihan hari kerja/akhir pekan, dan pemilih kebijakan pra-/pasca-4 Sep 2012 akan dihubungkan pada Fase 5.",

        # View 02 — Route & Fare Analysis
        "v2_kicker": "Tampilan 02 · Kebijakan & Dekomposisi",
        "v2_title": "Analisis Rute & Tarif",
        "v2_subtitle": "Bandingkan prediksi ML independen terhadap asumsi kebijakan tarif historis NYC TLC 2009–2015 yang disederhanakan.",
        "v2_breakdown_title": "Rincian Tarif Editorial",
        "v2_breakdown_caption": "Prediksi ML dan estimasi berbasis aturan historis tetap dipisahkan secara ketat (kalkulator aktif pada Fase 4)",
        "v2_policy_title": "Referensi Kebijakan Tarif Historis",
        "v2_policy_period_pre": "Pra-4 Sep 2012",
        "v2_policy_period_post": "Pasca-4 Sep 2012",
        "v2_period_pre_dates": "1 Jan 2009 – 3 Sep 2012",
        "v2_period_post_dates": "4 Sep 2012 – 30 Jun 2015",
        "v2_comp_initial": "Tarif awal",
        "v2_comp_distance": "Tarif jarak argo",
        "v2_comp_jfk": "Tarif flat JFK–Manhattan",
        "v2_comp_overnight": "Biaya tambahan malam (20:00–06:00)",
        "v2_comp_rush": "Biaya tambahan jam sibuk hari kerja (16:00–20:00)",
        "v2_comp_mta": "Biaya tambahan MTA State (catatan terverifikasi)",
        "v2_comp_improvement": "Biaya tambahan peningkatan taksi (mulai 1 Jan 2015)",
        "v2_policy_note": "Biaya tunggu lalu lintas lambat, tol, tip, dan pengecualian hari libur tidak disertakan tanpa data durasi; keluaran akan diberi label Estimasi Historis TLC yang Disederhanakan.",
        "v2_scrubber_title": "Simulasi Waktu & Kebijakan",
        "v2_scrubber_desc": "Penggeser jam interaktif (0–23), pilihan hari kerja/akhir pekan, dan pemilih era Pra-2012 / Pasca-2012. Catatan: perubahan Pra-/Pasca-2012 hanya mengubah estimasi aturan TLC karena model awal 10 fitur tidak memiliki fitur tahun.",
        "v2_comparator_title": "Perbandingan Skenario A / B",
        "v2_comparator_desc": "Perbandingan berdampingan untuk dua konfigurasi perjalanan (rute, penumpang, tanggal, waktu, model) akan diaktifkan pada Fase 5.",
        "v2_scenario_a": "Skenario A",
        "v2_scenario_b": "Skenario B",

        # View 03 — Model & Data Explorer
        "v3_kicker": "Tampilan 03 · Dataset & Diagnostik",
        "v3_title": "Eksplorasi Model & Data",
        "v3_subtitle": "Telusuri distribusi perjalanan Kaggle terverifikasi, skema asli 10 fitur, serta feature importance masing-masing model secara terpisah.",
        "v3_dataset_title": "Profil Dataset & Pembersihan",
        "v3_dataset_desc": "Grafik Plotly interaktif dari dataset terverifikasi akan dihubungkan pada Fase 5 tanpa mengumpulkan seluruh DataFrame Spark mentah ke memori.",
        "v3_chart_slot_title": "Grid Grafik Plotly Interaktif — Menunggu Fase 5",
        "v3_chart_slot_desc": "Visualisasi rencana: distribusi tarif, distribusi jarak, profil jam jemput, kepadatan lokasi jemput, scatter jarak vs. tarif, heatmap korelasi, feature importance RF/GBT terpisah, matriks hari-jam, dan pergeseran tarif pra/pasca Sep 2012.",
        "v3_chart_fare_dist": "Distribusi Tarif (USD)",
        "v3_chart_dist_hist": "Distribusi Jarak Perjalanan (mil)",
        "v3_chart_hour_profile": "Volume Penjemputan per Jam (UTC)",
        "v3_chart_axis_fare": "Tarif (USD)",
        "v3_chart_axis_distance": "Jarak (mil)",
        "v3_chart_axis_count": "Jumlah Perjalanan",
        "v3_schema_title": "Skema Asli 10 Fitur Model (Terverifikasi)",
        "v3_schema_caption": "Urutan input eksak dipertahankan dari pyspark.ipynb (Sel 30 & 33)",
        "v3_col_order": "#",
        "v3_col_feature": "Nama Fitur",
        "v3_col_type": "Tipe",
        "v3_col_range": "Rentang Valid",
        "v3_col_role": "Peran",
        "v3_role_coord": "Koordinat spasial",
        "v3_role_pax": "Jumlah penumpang",
        "v3_role_dist": "Jarak Equirectangular (R=3959 mil)",
        "v3_role_time": "Komponen waktu (UTC di aplikasi)",
        "v3_importance_title": "Perbandingan Feature Importance",
        "v3_importance_desc": "Feature importance Random Forest dan GBT akan diplot secara terpisah pada Fase 5 (tidak dirata-rata tanpa justifikasi metodologis).",

        # View 04 — Model Audit & Comparison
        "v4_kicker": "Tampilan 04 · Transparansi & Konteks Evaluasi",
        "v4_title": "Audit & Perbandingan Model",
        "v4_subtitle": "Bandingkan metrik terverifikasi secara ketat bersama konteks populasi latih, filter target, dan split evaluasi.",
        "v4_table_title": "Model Terdaftar & Konteks Evaluasi Terverifikasi",
        "v4_table_caption": "Metrik dari populasi dan split evaluasi yang berbeda tidak boleh diperingkatkan sebagai satu leaderboard sebanding.",
        "v4_col_model": "Model",
        "v4_col_framework": "Framework",
        "v4_col_status": "Status Live",
        "v4_col_eval": "Split Evaluasi",
        "v4_col_rmse": "RMSE",
        "v4_col_mae": "MAE",
        "v4_col_r2": "R²",
        "v4_col_coverage": "Cakupan Target",
        "v4_col_airport": "Dukungan Bandara",
        "v4_eval_in_sample": "In-sample",
        "v4_eval_holdout": "Holdout (7.174)",
        "v4_status_planned": "Fase 3 (Repro.)",
        "v4_status_metadata": "Metadata Saja",
        "v4_airport_limited": "Terbatas (≤$22.25)",
        "v4_airport_included": "Tercakup (catatan)",
        "v4_limitations_title": "Temuan Discrepancy & Keterbatasan Audit",
        "v4_lim_1": "Kebocoran evaluasi di pyspark.ipynb awal: RF (2.2794) dan GBT (2.1684) dinilai pada train_data_sampled, sehingga metrik tersebut adalah training error (in-sample).",
        "v4_lim_2": "Ketidaksesuaian dataset di notebook awal: sel berpindah dari 55.423.856 baris ke 1.048.575 baris (batas potongan Excel); sampel 10% = 95.942 baris.",
        "v4_lim_3": "Filter target IQR [-$3.75, $22.25] membiarkan tarif negatif sambil membuang tarif flat bandara dan perjalanan jarak jauh yang sah.",
        "v4_lim_4": "Perbedaan zona waktu: notebook awal tidak mengatur spark.sql.session.timeZone=UTC sehingga timestamp UTC bergeser +7 jam (WIB). Inferensi dashboard baru memakai UTC.",
        "v4_lim_5": "Metrik XGBoost (RMSE 4.0884, MAE 1.7655, R² 0.8133) berasal dari populasi holdout lebih luas $2.50–$250.00 dan TIDAK sebanding langsung dengan angka in-sample filter IQR.",
        "v4_deployment_title": "Catatan Runtime & Artefak",
        "v4_deployment_desc": "Notebook awal tidak menyimpan biner model terlatih. Opsi A akan melatih ulang RF & GBT dalam skrip terpisah dan mengevaluasi persistensi Windows yang aman (winutils.exe belum terpasang lokal).",

        # Footer
        "footer_left": "NYC FARE DESK · Ujian Tengah Semester Big Data & AI · Calvin Nathaniel Melciades & Kavin Hibrizy Pradipto Eska",
        "footer_right": "Dataset: Kaggle NYC Taxi Fare Prediction (2009–2015) · Fondasi Fase 1",
    },
}


def get_lang() -> str:
    """Return active language from Streamlit session state (or default)."""
    try:
        import streamlit as st

        lang = st.session_state.get("lang", DEFAULT_LANG)
        return lang if lang in SUPPORTED_LANGS else DEFAULT_LANG
    except Exception:
        return DEFAULT_LANG


def set_lang(lang: str) -> str:
    """Persist selected language safely in Streamlit session state."""
    normalized = lang if lang in SUPPORTED_LANGS else DEFAULT_LANG
    try:
        import streamlit as st

        st.session_state["lang"] = normalized
    except Exception:
        pass
    return normalized


def t(key: str, lang: str | None = None, **kwargs: Any) -> str:
    """Translate a centralized key for the active (or specified) language."""
    active_lang = lang if lang in SUPPORTED_LANGS else get_lang()
    lang_dict = TRANSLATIONS.get(active_lang, TRANSLATIONS[DEFAULT_LANG])
    text = lang_dict.get(key)
    if text is None:
        text = TRANSLATIONS[DEFAULT_LANG].get(key, f"[MISSING:{key}]")
    if kwargs:
        return text.format(**kwargs)
    return text


def validate_translations() -> dict[str, list[str]]:
    """Return missing or empty keys comparing English and Indonesian catalogs."""
    en_keys = set(TRANSLATIONS["en"].keys())
    id_keys = set(TRANSLATIONS["id"].keys())
    return {
        "missing_in_id": sorted(en_keys - id_keys),
        "missing_in_en": sorted(id_keys - en_keys),
        "empty_in_en": sorted(k for k, v in TRANSLATIONS["en"].items() if not str(v).strip()),
        "empty_in_id": sorted(k for k, v in TRANSLATIONS["id"].items() if not str(v).strip()),
    }
