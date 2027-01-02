## GDrive Klient 1.0.1

- **Linux a Windows** – přihlášení přes webový prohlížeč s PKCE. Po návratu z Googlu aplikace ověří odpověď a zobrazí výsledek. Pokud Google vyžaduje údaje desktopového klienta, nabídne import registrace a zopakuje přihlášení. Registrace se používá také pro obnovování přístupu.
- **Android** – přihlášení přes služby Google Play. Opravené zpracování zrušeného výběru účtu a síťových potíží při obnovování přístupu. Aktualizace je podepsaná stejným certifikátem jako 1.0.0.
- **Zelená ikona** na Androidu i počítači.

### Instalace
Fedora používá RPM, Debian a Ubuntu DEB. Ve Windows x64 rozbal celý ZIP a spusť GDrive-Klient.exe. Před aktualizací ukonči starou verzi v systémové liště. Pro Android 8 a novější použij APK. Soubor SHA256SUMS obsahuje kontrolní součty.

### Přístup k Disku Google
Veřejné balíčky neobsahují soukromý JSON. Pokud ho Google vyžádá, zvol vlastní registraci typu Desktop app s povoleným Google Drive API. Dostupnost účtu závisí na stavu ověření a seznamu testerů projektu Google. Výsledek přihlášení zkontroluj v aplikaci.

Synchronizace na PC přenáší změny včetně smazání oběma směry. Při prvním spuštění použij prázdnou složku a měj samostatnou zálohu.

[Web](https://krovak1.github.io/gdrive/) · [Ochrana osobních údajů](https://krovak1.github.io/gdrive/privacy/)
