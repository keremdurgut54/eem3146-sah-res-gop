# EEM3146 Elektrik Piyasası Dersi — Şah RES 2025 GÖP Tahmin ve Teklif Sistemi

Bu depo, Bandırma Onyedi Eylül Üniversitesi **EEM3146 Elektrik Piyasası Dersi (2026–2027 Güz Dönemi)** Ara Sınav Ödevi kapsamında **ŞAH RES (40W00000004812L-1508)** için 2025 yılı (8.760 saat) Gün Öncesi Piyasası (GÖP) üretim tahmini, teklif optimizasyonu, gelir ve dengesizlik ceza hesaplamalarını içerir.

## Klasör Yapısı
- `data/sah_res_2025_birlesik_veri.csv`: EPİAŞ Şeffaflık Platformu'ndan alınan 2025 yılı saatlik Şah RES üretimi, PTF, SMF, Pozitif/Negatif Dengesizlik Fiyatları ve SMF Yön birleştirilmiş veri seti.
- `src/sah_res_gop_analiz.py`: Tahmin modeli, Monte Carlo senaryolu teklif optimizasyonu ve 2025 piyasa/dengesizlik simülasyon kodu.
- `results/ozet_karsilastirma_tablosu.csv`: Stratejilerin 2025 yıllık gelir, dengesizlik ve hata metrikleri özeti.
- `results/sah_res_2025_saatlik_sonuclar.csv`: 8.760 saatlik tahmin ve teklif sonuçları.
- `results/sah_res_2025_analiz.png`: Karşılaştırma grafikleri.
- `requirements.txt`: Gerekli Python kütüphaneleri.

## Çalıştırma
```bash
pip install -r requirements.txt
python src/sah_res_gop_analiz.py
```
