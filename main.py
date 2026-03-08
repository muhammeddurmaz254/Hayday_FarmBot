import cv2
import numpy as np
import time
import pyautogui
import mss
import math

def find_all_images(template_path, threshold=0.75, min_distance=40):
    """
    Ekrandaki bir goruntunun tum eslesmelerini bulur ve merkez koordinatlarinin listesini dondurur
    Ayni nesnenin birden fazla kez algilanmasini onlemek icin min_distance ile filtreleme yapar
    """
    with mss.mss() as sct:
        # tum ekrani yakala
        monitor = sct.monitors[1]
        screenshot = np.array(sct.grab(monitor))
        
        # ekrani gri tona cevir
        img_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGRA2GRAY)
        
        # sablonu yukle
        template = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
        
        if template is None:
            print(f"'{template_path}' resmi bulunamadi!")
            return []
            
        h, w = template.shape
        
        # OpenCV ile ekranda coklu arama
        res = cv2.matchTemplate(img_gray, template, cv2.TM_CCOEFF_NORMED)
        loc = np.where(res >= threshold)
        
        points = []
        for pt in zip(*loc[::-1]):
            # max_loc resmin sol ust kosesidir, merkez noktasina tiklamak icin
            center_x = pt[0] + (w // 2) + monitor["left"]
            center_y = pt[1] + (h // 2) + monitor["top"]
            points.append((center_x, center_y))
            
        # filtreleme: birbirine cok yakin olan, ayni tarlaya ait mukerrer pikselleri ele
        filtered_points = []
        for p in points:
            is_close = False
            for fp in filtered_points:
                # iki nokta arasindaki mesafe min_distance'dan kucukse ayni tarla say
                if math.hypot(p[0] - fp[0], p[1] - fp[1]) < min_distance:
                    is_close = True
                    break
            if not is_close:
                filtered_points.append(p)
                
        return filtered_points

def find_image_center(template_path, threshold=0.25):
    """ Ekrandaki tek bir goruntuyu arar ve bulursa merkezinin (X, Y) koordinatini dondurur. (Orak icin kullanilacak) """
    points = find_all_images(template_path, threshold=threshold, min_distance=30)
    if points:
        return points[0]
    return None

def harvest_all_crops(field_img_path, sickle_img_path):
    """
    Ekranda GoRuNEN TuM TARLALARI bulup, tek bir surukleme hamlesiyle sirayla bicen fonksiyon.
    Eger geriye kalan tarlalar olursa tekrar kontrol eder ve onlari da bicer.
    """
    tur_sayisi = 1
    while True:
        print(f"--- Hasat Turu {tur_sayisi} ---")
        print(f"1. Ekranda '{field_img_path}' (Tarlalar) araniyor...")
        fields = find_all_images(field_img_path, threshold=0.50, min_distance=30)
        
        if not fields:
            if tur_sayisi == 1:
                print("Ekranda hic tarla bulunamadi! (Belki resimleri henuz koymadiniz veya orantisiz)")
            else:
                print("Tum tarlalar basariyla hasat edildi! Baska bugday kalmadi.")
            break # donguden cik, islem bitti
            
        print(f"Ekranda toplam {len(fields)} adet tarla tespit edildi!")
        
        # Menuyu ve oragi acmak icin ilk buldugumuz tarlaya tiklayalim (Tam ortasina degil, 20 piksel sagina tikliyoruz)
        start_field_x, start_field_y = fields[0]
        click_x = start_field_x + 15
        print(f"2. oragi cikarmak icin ilk tarlaya tiklaniyor: ({click_x}, {start_field_y})")
        pyautogui.click(click_x, start_field_y + 15)
        
        # oragin acilmasi ve yukari cikmasi animasyon suresi
        time.sleep(0.8)
        
        print(f"3. Ekranda '{sickle_img_path}' (orak) araniyor...")
        sickle_coords = find_image_center(sickle_img_path, threshold=0.75)
        
        if not sickle_coords:
            print("Orak ekranda bulunamadi! tiklama menuyu acmamis olabilir. Tekrar deneniyor...")
            time.sleep(1) # biraz bekle ve tekrar dene
            continue
            
        sickle_x, sickle_y = sickle_coords
        print(f"Orak bulundu! Konum: ({sickle_x}, {sickle_y}). Tutuluyor...")
        
        # Oraga fareyi gotur ve farenin sol tusuna basili tut
        pyautogui.moveTo(sickle_x, sickle_y, duration=0.2)
        pyautogui.mouseDown(button='left')
        time.sleep(0.2)
        
        print("4. Tum tarlalar biciliyor (Orak surukleniyor)...")
        
        # bulunan tum tarla koordinatlarinin uzerinden sirayla gec
        # entities klasorundeki tarla.png resminin bulundugu koordinatlarin hitbox'i,
        # 15 er piksel sagda ve asagida oldugu icin 15 er piksel ekliyoruz
        for target_x, target_y in fields:
            pyautogui.moveTo(target_x + 15, target_y + 15, duration=0.15)
            
        # islem bitince farenin sol tusunu serbest birak
        pyautogui.mouseUp(button='left')
        print(f"hasat turu {tur_sayisi} tamamlandi!\n")
        
        print("sonraki tur icin 5 saniye bekleniyor...")
        for i in range(5):
            print(f"{i+1}...")
            time.sleep(1)
        tur_sayisi += 1

if __name__ == "__main__":
    
    print("Lutfen HayDay oyununa gecis yapin.")
    print("Islem 5 saniye icinde baslayacak...\n")
    
    # Oyuna gecilmesi icin geri sayim
    for i in range(5, 0, -1):
        print(f"{i}...")
        time.sleep(1)
        
    harvest_all_crops(r'c:\Users\muhammed\Desktop\Code\PROJELERIM\Hayday Farmbot\entities\tarla.png', r'c:\Users\muhammed\Desktop\Code\PROJELERIM\Hayday Farmbot\entities\orak.png')
    
