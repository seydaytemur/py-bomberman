# Multiplayer Bomberman

Python, Pygame ve Socket kullanılarak geliştirilmiş, TCP/IP tabanlı ve yerel ağ üzerinden oynanabilen basit bir çok oyunculu (multiplayer) Bomberman/Labirent oyunudur.

## Özellikler
- **İstemci-Sunucu (Client-Server) Mimarisi**: Bir sunucu oyun durumunu ve çarpışmaları yönetir, istemciler ise oyuncu hareketlerini gönderip ekranı çizer.
- **Daemon Threads**: Ağ iletişimi, oyun arayüzünü (Pygame) dondurmamak için arka planda çalışan ayrı thread'ler ile asenkron olarak sağlanır.
- **Eşzamanlı (Real-time) Oynanış**: Birden fazla oyuncu aynı haritada birbiriyle anlık olarak kapışabilir.
- **Çarpışma Kontrolü (Collision Detection)**: 0'lar (yol) ve 1'lerden (duvar) oluşan matris tabanlı bir harita üzerinde katı duvarların içinden geçilmesi engellenir.

## Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.x
- `pygame` kütüphanesi

Bağımlılıkları kurmak için terminalinizde şu komutu çalıştırın:
```bash
pip install -r requirements.txt
```

### 1. Sunucuyu Başlatma
Oyunu oynamak için **öncelikle** oyun dünyasını yönetecek olan sunucuyu başlatmanız gerekir:
```bash
python server.py
```
*(Sunucu siz kapatana kadar arka planda çalışıp dinlemeye devam edecektir. Pencere açılmaz, sadece terminalde log yazar.)*

### 2. İstemcileri (Oyuncuları) Başlatma
Sunucu başarıyla çalıştıktan sonra, **yeni bir terminal penceresi açarak** birinci oyuncuyu oyuna dahil edebilirsiniz:
```bash
python client.py
```

Eğer bir arkadaşınızla (veya tek başınıza test etmek için) **ikinci bir oyuncu** açmak isterseniz, tamamen yeni bir terminal penceresi daha açıp aynı şekilde `python client.py` komutunu çalıştırmanız yeterlidir. Karşınıza ikinci bir oyun penceresi çıkacak ve karakteriniz farklı bir renkte farklı bir köşede doğacaktır.

## Nasıl Oynanır?
- **Hareket Etmek İçin**: Klavye Yön Tuşları (Ok Tuşları) `↑ ↓ ← →`
- **Bomba Bırakmak İçin**: `BOŞLUK (Space)` tuşu

**Oyun Mantığı**: 
- Hedefiniz rakibinizi köşeye sıkıştırıp, patlayacak olan bombanın menzili (artı şeklinde) içerisine hapsetmektir. 
- Bir bomba bıraktığınızda siyah ve kırmızı renklerde belirir ve tam **3 saniye** sonra patlar.
- Patlama alevi turuncu renkli bir artı işareti şeklinde ekranda belirir.
- Eğer patlama alevi sizin üzerinize gelirse (kendi bombanız dahil), ölürsünüz ve ekranda **OLDUN!** yazısı belirir. Kendi bıraktığınız bombadan da hızla uzaklaşmayı unutmayın!
