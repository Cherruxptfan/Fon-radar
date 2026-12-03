# Fon Radar — gerçek TEFAS verisi

## Özellikler
- fonfiyat.com.tr üzerinden TEFAS kaynaklı fon listesi ve dönemsel getiriler
- API sunucu tarafında 1 saat önbellek
- Fon geçmiş fiyat CSV uç noktası ve fiyat grafiği
- Geçmiş veriden RSI, hareketli ortalama, maksimum düşüş ve momentum analizi
- AL / İZLE / SAT teknik sinyalleri (otomatik emir değildir)
- 10.000 TL örnek portföy hesaplayıcısı

## Ücretsiz yayınlama (Render)
1. Bu ZIP'i bilgisayarında aç.
2. İçindeki klasörü GitHub'a yeni bir repository olarak yükle.
3. Render.com hesabı aç ve GitHub hesabını bağla.
4. New > Blueprint seç, bu repository'yi seç. `render.yaml` ücretsiz web servisini oluşturur.
5. Deploy bitince Render'ın verdiği `https://....onrender.com` adresini telefonda aç.

İlk istekten sonra Render ücretsiz servisinin uyanması bir dakika kadar sürebilir. 15 dakika trafik olmazsa uykuya geçebilir.

## Veri
Kaynak: fonfiyat.com.tr / TEFAS. Fon fiyatları iş günlerinde günlük yayımlanır; saniyelik borsa verisi değildir.
API dokümanı: https://fonfiyat.com.tr/api
Üçüncü taraf sağlayıcının erişilebilirliği ve veri doğruluğu garanti edilmez. Uygulama veriyi çekemezse hata gösterir; eski/demo fiyat üretmez.

## Not
Teknik AL/İZLE/SAT sınıflandırmaları geçmiş fiyatların teknik göstergelerinden türetilmiş araştırma sinyalleridir; yatırım tavsiyesi veya getiri garantisi değildir.
