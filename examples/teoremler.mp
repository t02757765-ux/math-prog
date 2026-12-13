# teoremler.mp — Hazır teorem kütüphanesi (v0.5)

# --- Pisagor: bilinenleri ver, bilinmeyeni çöz ---
yaz "3-4-5 üçgeni:", teorem("pisagor", "a", 3, "b", 4)
yaz "hipotenüs 13, bir kenar 5:", teorem("pisagor", "c", 13, "a", 5)

# --- Fizik ---
yaz "hız:", teorem("hiz", "mesafe", 120 km, "zaman", 1.5 sa)
yaz "kuvvet:", teorem("kuvvet", "kutle", 5, "ivme", 2)
yaz "ohm:", teorem("ohm", "voltaj", 12, "akim", 2)

# --- Geometri ---
yaz "çember alanı:", teorem("cemberAlan", "r", 2)
yaz "küre hacmi:", teorem("kureHacim", "r", 3)

# --- Finans ve sağlık ---
yaz "basit faiz:", teorem("basitFaiz", "anapara", 1000, "oran", 5, "zaman", 2)
yaz "VKI:", teorem("vki", "kutle", 70, "boy", 1.75)

# --- Formülü gör ---
yaz teorem("pisagor")
