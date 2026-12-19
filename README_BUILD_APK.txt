SHIVAM ENTERPRISE - ANDROID APP
================================
App-e ki ache:
  1) Data Entry               (Consumer Data Entry, desktop-er moto)
  2) Search / Edit / Delete   (Name / Mobile / Issue No / App No / Office Rcvd No diye search)
  + upore "Import" button     (computer-er courier_data.db phone-e ana)

------------------------------------------------------------
APK BANANOR PODDHOTI (free, computer-e kichu install korte hobe na)
------------------------------------------------------------
1. https://github.com -e free account khulun (thakle login korun).
2. "New repository" -> naam: shivam-mobile -> "Private" select korun -> Create.
   (Private rakhun, karon ei folder-e app-er signing key ache.)
3. Repository-te "Add file" -> "Upload files" chepe ei zip-er bhetorer SOB file
   (main.py, store.py, buildozer.spec, icon.png, presplash.png, debug.keystore)
   drag kore din -> "Commit changes".
4. Ekhon workflow file jog korun:
   "Add file" -> "Create new file" -> naam-er ghore hubohu likhun:
        .github/workflows/build-apk.yml
   (slash dile folder nijei toiri hoy). Zip-er  build-apk.yml  file-ta khule
   tar sob lekha copy kore ekhane paste korun -> "Commit changes".
5. Upore "Actions" tab -> bam pashe "Build APK" -> "Run workflow" -> Run.
   (Prothom bar 25-40 minute lage. Sobuj tick ashle hoye geche.)
6. Oi run-e click korun -> nichey "Artifacts" -> "ShivamEnterprise-APK"
   download korun (zip) -> khulle .apk file pabenn.

Kono step-e lal (X) error ashle: "Build APK" step-er lekha copy kore amake pathan,
ami thik kore dibo.

------------------------------------------------------------
PHONE-E INSTALL
------------------------------------------------------------
1. .apk file-ta phone-e pathan (USB / WhatsApp / Google Drive).
2. Phone-e file-ta chapun -> "Install unknown apps" allow korun -> Install.

------------------------------------------------------------
COMPUTER-ER PURONO DATA PHONE-E ANA
------------------------------------------------------------
1. Computer-e jekhane software-er  database.py  ache, oi ek-i folder-er
      courier_data.db
   file-ta phone-e pathan (USB / WhatsApp / Google Drive).
2. App kholun -> upore "Import" -> "Select File" -> courier_data.db select korun.
3. Duti option:
   - Add New Only : shudhu notun record jog hobe (ek file bar bar dilew duplicate hobe na)
   - Replace All  : phone-er sob record muche computer-er data boshbe
     (replace-er age app nijei ekta backup copy rekhe dey)
Note: Photo / Documents attachment phone-e ashbe na (app-e oi feature nei).

------------------------------------------------------------
GURUTTOPURNO
------------------------------------------------------------
* Data phone-er bhetore thake. App UNINSTALL korle data muche jabe.
* Notun version install korte hole: abar Build korun, notun apk purono-r upor
  install korun (uninstall korben na) - data thakbe, karon signing key ek-i.
* Phone-er record computer-e niye jaoar (export) option ekhon nei -
  chaile jog kore dewa jay.
