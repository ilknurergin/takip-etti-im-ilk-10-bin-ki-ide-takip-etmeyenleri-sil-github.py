import time
from atproto import Client

# --- GİRİŞ BİLGİLERİ ---
HANDLE = "becaecosystem.bsky.social" 
PASSWORD = "2222-1111-0000-1111" # Güncel şifrenle yenilendi

def bsky_temizlik():
    client = Client()
    try:
        client.login(HANDLE, PASSWORD)
        print(f"Başarıyla giriş yapıldı: {HANDLE}")
    except Exception as e:
        print(f"Giriş hatası: {e}")
        return
    
    print("Veriler çekiliyor (En eski 10.000 kişi taranacak)...")

    # Tüm takip listesini çekiyoruz
    all_following = []
    cursor = None
    while True:
        res = client.get_follows(actor=HANDLE, cursor=cursor)
        for follow in res.follows:
            all_following.append({'did': follow.did, 'handle': follow.handle})
        
        if not res.cursor:
            break
        cursor = res.cursor
        print(f"Takip listesi taranıyor: {len(all_following)} kişi...")

    # --- STRATEJİ UYGULAMASI ---
    # Listeyi ters çeviriyoruz (En eski takipler temizlik sırasına girer)
    all_following.reverse() 
    
    # En eski 10.000 kişiyi hedef alıyoruz. 
    # Bu sayede listenin sonundaki yeni 4.000-5.000 kişi güvende kalır.
    target_list = all_following[:10000]
    
    print(f"\nEn eski {len(target_list)} kişi incelemeye alındı.")
    print("Yeni eklenen pırıltılara zaman tanıyoruz, onlara dokunulmuyor. ✨")

    # Takipçilerini çek (Seni takip edenleri ayıklamak için)
    followers = set()
    cursor = None
    while True:
        res = client.get_followers(actor=HANDLE, cursor=cursor)
        for follower in res.followers:
            followers.add(follower.did)
        if not res.cursor:
            break
        cursor = res.cursor

    # Filtrele: Hedef listede olup seni takip etmeyenleri bul
    silinecekler = [user for user in target_list if user['did'] not in followers]
    print(f"Seni takip etmeyen {len(silinecekler)} eski kullanıcı bulundu.")
    print("-" * 30)

    sayac = 0
    for user in silinecekler:
        try:
            relationship = client.app.bsky.graph.get_relationships({'actor': HANDLE, 'others': [user['did']]})
            
            if relationship.relationships[0].following:
                uri = relationship.relationships[0].following
                client.unfollow(uri) 
                
                sayac += 1
                print(f"{sayac}. Takipten çıkıldı (Eski): {user['handle']}")
                
                # 5 saniye güvenli mola
                time.sleep(5) 

                # Her 50 kişide bir 1 dakika derin mola
                if sayac % 50 == 0:
                    print("\n--- Hesap sağlığı için 1 dakika dinleniyorum... ---")
                    time.sleep(60)
            
        except Exception as e:
            if "Rate limit exceeded" in str(e):
                print("Bluesky hız limiti uyarısı! 5 dakika mola...")
                time.sleep(300)
            else:
                print(f"Hata ({user['handle']}): {e}")
                time.sleep(5)

    print(f"\nİşlem tamamlandı! Toplam {sayac} eski hesap temizlendi.")

if __name__ == "__main__":
    bsky_temizlik()