import os
import time
import shutil
import locale
import calendar
import threading
from datetime import date, datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
import requests

from kivy.app import App
from kivy.clock import Clock
from kivy.utils import platform
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.progressbar import ProgressBar

ARCHIEF_START = date(1978, 6, 19)
VANDAAG = date.today()
Window.clearcolor = (0.11, 0.12, 0.14, 1)

VERTALINGEN = {
    "nl": {
        "lang_name": "Nederlands",
        "title": "Garfield Archief (Android)",
        "folder": "Opslagmap:",
        "quality": "Kwaliteit:",
        "from": "Van:",
        "to": "T/m:",
        "start_dl": "Download",
        "stop": "Stop",
        "btn_month": "Deze maand",
        "btn_today": "Vandaag",
        "btn_last_year": "Vorig jaar",
        "btn_usb": "Kopieer vorig jaar -> USB",
        "search_hint": "Zoek scène of tekst (Engels)...",
        "search_btn": "Zoek",
        "log_stop_req": "[INFO] Stoppen aangevraagd...",
        "log_dl_start": "Bereik {start} t/m {end}: {total} nieuwe strips...",
        "log_today_ok": "[OK] Strip van vandaag",
        "log_rate_limit": "[RATE LIMIT] Wacht {wait}s...",
        "log_not_found": "[NIET GEVONDEN] {date}",
        "log_err": "[FOUT {code}] {date}",
        "log_done": "Klaar!",
        "log_stopped": "Gestopt.",
        "log_searching": "Zoeken naar '{query}' (max {limit})...\n",
        "log_no_results": "Geen strips gevonden.",
        "status_local": "op telefoon",
        "status_remote": "niet lokaal",
        "log_match": "match",
        "log_search_rate": "[RATE LIMIT] Wacht 1 sec en probeer opnieuw.",
        "log_conn_err": "[VERBINDINGSFOUT] {err}",
        "usb_none": "[USB] Geen USB-stick gevonden in /storage. Sluit je PNY USB-C aan.",
        "usb_no_src": "[USB] Map {src} bestaat nog niet.",
        "usb_copying": "[USB] Kopiëren van {year} ({count} strips) naar {dst}...",
        "usb_done": "[USB] Klaar! {year} staat nu op je USB-stick.",
    },
    "en": {
        "lang_name": "English",
        "title": "Garfield Archive (Android)",
        "folder": "Storage folder:",
        "quality": "Quality:",
        "from": "From:",
        "to": "To:",
        "start_dl": "Download",
        "stop": "Stop",
        "btn_month": "This month",
        "btn_today": "Today",
        "btn_last_year": "Last year",
        "btn_usb": "Copy last year -> USB",
        "search_hint": "Search scene or text (English)...",
        "search_btn": "Search",
        "log_stop_req": "[INFO] Stop requested...",
        "log_dl_start": "Range {start} to {end}: {total} new strips...",
        "log_today_ok": "[OK] Today's strip",
        "log_rate_limit": "[RATE LIMIT] Waiting {wait}s...",
        "log_not_found": "[NOT FOUND] {date}",
        "log_err": "[ERROR {code}] {date}",
        "log_done": "Done!",
        "log_stopped": "Stopped.",
        "log_searching": "Searching for '{query}' (max {limit})...\n",
        "log_no_results": "No strips found.",
        "status_local": "on phone",
        "status_remote": "not local",
        "log_match": "match",
        "log_search_rate": "[RATE LIMIT] Wait 1s and try again.",
        "log_conn_err": "[CONNECTION ERROR] {err}",
        "usb_none": "[USB] No USB drive detected in /storage. Plug in your USB-C drive.",
        "usb_no_src": "[USB] Folder {src} does not exist yet.",
        "usb_copying": "[USB] Copying {year} ({count} strips) to {dst}...",
        "usb_done": "[USB] Done! {year} backed up to USB.",
    },
    "de": {
        "lang_name": "Deutsch",
        "title": "Garfield Archiv (Android)",
        "folder": "Speicherordner:",
        "quality": "Qualität:",
        "from": "Von:",
        "to": "Bis:",
        "start_dl": "Download",
        "stop": "Stopp",
        "btn_month": "Dieser Monat",
        "btn_today": "Heute",
        "btn_last_year": "Letztes Jahr",
        "btn_usb": "Letztes Jahr -> USB",
        "search_hint": "Szene oder Text suchen (Englisch)...",
        "search_btn": "Suchen",
        "log_stop_req": "[INFO] Stopp angefordert...",
        "log_dl_start": "Zeitraum {start} bis {end}: {total} neue Comics...",
        "log_today_ok": "[OK] Heutiger Comic",
        "log_rate_limit": "[RATE LIMIT] Warte {wait}s...",
        "log_not_found": "[NICHT GEFUNDEN] {date}",
        "log_err": "[FEHLER {code}] {date}",
        "log_done": "Fertig!",
        "log_stopped": "Gestoppt.",
        "log_searching": "Suche nach '{query}' (max {limit})...\n",
        "log_no_results": "Keine Comics gefunden.",
        "status_local": "auf Handy",
        "status_remote": "nicht lokal",
        "log_match": "Treffer",
        "log_search_rate": "[RATE LIMIT] Bitte 1 Sek. warten.",
        "log_conn_err": "[VERBINDUNGSFEHLER] {err}",
        "usb_none": "[USB] Kein USB-Stick unter /storage gefunden.",
        "usb_no_src": "[USB] Ordner {src} existiert nicht.",
        "usb_copying": "[USB] Kopiere {year} ({count} Comics) nach {dst}...",
        "usb_done": "[USB] Fertig! {year} auf USB gesichert.",
    },
    "fr": {
        "lang_name": "Français",
        "title": "Archives Garfield (Android)",
        "folder": "Dossier :",
        "quality": "Qualité :",
        "from": "Du :",
        "to": "Au :",
        "start_dl": "Télécharger",
        "stop": "Stop",
        "btn_month": "Ce mois",
        "btn_today": "Aujourd'hui",
        "btn_last_year": "An dernier",
        "btn_usb": "Copier an dernier -> USB",
        "search_hint": "Rechercher scène ou texte (Anglais)...",
        "search_btn": "Chercher",
        "log_stop_req": "[INFO] Arrêt demandé...",
        "log_dl_start": "Période {start} au {end} : {total} nouvelles planches...",
        "log_today_ok": "[OK] Planche du jour",
        "log_rate_limit": "[LIMITE] Pause {wait}s...",
        "log_not_found": "[INTROUVABLE] {date}",
        "log_err": "[ERREUR {code}] {date}",
        "log_done": "Terminé !",
        "log_stopped": "Arrêté.",
        "log_searching": "Recherche '{query}' (max {limit})...\n",
        "log_no_results": "Aucune planche trouvée.",
        "status_local": "sur téléphone",
        "status_remote": "non local",
        "log_match": "match",
        "log_search_rate": "[LIMITE] Attendez 1s et réessayez.",
        "log_conn_err": "[ERREUR CONNEXION] {err}",
        "usb_none": "[USB] Aucune clé USB détectée dans /storage.",
        "usb_no_src": "[USB] Le dossier {src} n'existe pas.",
        "usb_copying": "[USB] Copie de {year} ({count} planches) vers {dst}...",
        "usb_done": "[USB] Terminé ! {year} copié sur USB.",
    },
    "es": {
        "lang_name": "Español",
        "title": "Archivo Garfield (Android)",
        "folder": "Carpeta:",
        "quality": "Calidad:",
        "from": "Desde:",
        "to": "Hasta:",
        "start_dl": "Descargar",
        "stop": "Parar",
        "btn_month": "Este mes",
        "btn_today": "Hoy",
        "btn_last_year": "Año pasado",
        "btn_usb": "Copiar año pasado -> USB",
        "search_hint": "Buscar escena o texto (Inglés)...",
        "search_btn": "Buscar",
        "log_stop_req": "[INFO] Deteniendo...",
        "log_dl_start": "Rango {start} a {end}: {total} tiras nuevas...",
        "log_today_ok": "[OK] Tira de hoy",
        "log_rate_limit": "[LÍMITE] Esperando {wait}s...",
        "log_not_found": "[NO ENCONTRADO] {date}",
        "log_err": "[ERROR {code}] {date}",
        "log_done": "¡Listo!",
        "log_stopped": "Detenido.",
        "log_searching": "Buscando '{query}' (máx {limit})...\n",
        "log_no_results": "No se encontraron tiras.",
        "status_local": "en teléfono",
        "status_remote": "no local",
        "log_match": "coincidencia",
        "log_search_rate": "[LÍMITE] Espera 1s e intenta de nuevo.",
        "log_conn_err": "[ERROR CONEXIÓN] {err}",
        "usb_none": "[USB] No se detectó memoria USB en /storage.",
        "usb_no_src": "[USB] La carpeta {src} no existe.",
        "usb_copying": "[USB] Copiando {year} ({count} tiras) a {dst}...",
        "usb_done": "[USB] ¡Listo! {year} copiado al USB.",
    },
}


def detect_lang():
    try:
        code = (locale.getdefaultlocale()[0] or "").split("_")[0].lower()
        if code in VERTALINGEN:
            return code
    except Exception:
        pass
    return "nl"


class GarfieldAndroidApp(App):
    def build(self):
        self.lang = detect_lang()
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "GarfieldArchiverAndroid/1.0"})
        self.rate_lock = threading.Lock()
        self.laatste_start = 0.0
        self.bezig = False
        self.stop_gevraagd = False
        self.kwaliteit = "sd"

        if platform == "android":
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.READ_EXTERNAL_STORAGE,
                Permission.WRITE_EXTERNAL_STORAGE,
            ])
            default_dir = "/storage/emulated/0/Garfs"
        else:
            default_dir = os.path.join(os.path.expanduser("~"), "Garfs")

        root = BoxLayout(orientation="vertical", padding="12dp", spacing="8dp")

        # --- Top Bar ---
        top = BoxLayout(size_hint_y=None, height="42dp", spacing="8dp")
        self.lbl_title = Label(text="", bold=True, font_size="18sp", halign="left")
        self.lbl_title.bind(size=self.lbl_title.setter("text_size"))
        top.add_widget(self.lbl_title)

        self.name_to_code = {VERTALINGEN[k]["lang_name"]: k for k in VERTALINGEN}
        self.lang_spinner = Spinner(
            text=VERTALINGEN[self.lang]["lang_name"],
            values=list(self.name_to_code.keys()),
            size_hint_x=None,
            width="125dp",
        )
        self.lang_spinner.bind(text=self.on_lang_change)
        top.add_widget(self.lang_spinner)
        root.add_widget(top)

        # --- Folder & Quality ---
        row_dir = BoxLayout(size_hint_y=None, height="42dp", spacing="6dp")
        self.lbl_folder = Label(text="", size_hint_x=None, width="95dp")
        self.txt_folder = TextInput(text=default_dir, multiline=False, font_size="14sp")
        self.btn_qual = Button(text="SD", size_hint_x=None, width="60dp")
        self.btn_qual.bind(on_release=self.toggle_quality)
        row_dir.add_widget(self.lbl_folder)
        row_dir.add_widget(self.txt_folder)
        row_dir.add_widget(self.btn_qual)
        root.add_widget(row_dir)

        # --- Date Range ---
        row_dates = BoxLayout(size_hint_y=None, height="42dp", spacing="6dp")
        self.lbl_from = Label(text="", size_hint_x=None, width="45dp")
        self.txt_start = TextInput(text=VANDAAG.strftime("%Y-%m-01"), multiline=False)
        self.lbl_to = Label(text="", size_hint_x=None, width="45dp")
        self.txt_end = TextInput(text=VANDAAG.strftime("%Y-%m-%d"), multiline=False)
        row_dates.add_widget(self.lbl_from)
        row_dates.add_widget(self.txt_start)
        row_dates.add_widget(self.lbl_to)
        row_dates.add_widget(self.txt_end)
        root.add_widget(row_dates)

        # --- Preset Date Buttons ---
        row_presets = GridLayout(cols=3, size_hint_y=None, height="40dp", spacing="6dp")
        self.btn_month = Button(on_release=lambda *_: self.set_month())
        self.btn_today = Button(on_release=lambda *_: self.set_today())
        self.btn_last_year = Button(on_release=lambda *_: self.set_last_year())
        row_presets.add_widget(self.btn_month)
        row_presets.add_widget(self.btn_today)
        row_presets.add_widget(self.btn_last_year)
        root.add_widget(row_presets)

        # --- Download / Stop / USB Backup ---
        row_actions = BoxLayout(size_hint_y=None, height="44dp", spacing="6dp")
        self.btn_dl = Button(background_color=(0.18, 0.62, 0.32, 1), bold=True)
        self.btn_dl.bind(on_release=self.start_download)
        self.btn_stop = Button(background_color=(0.75, 0.22, 0.22, 1), disabled=True, size_hint_x=0.45)
        self.btn_stop.bind(on_release=self.stop_download)
        row_actions.add_widget(self.btn_dl)
        row_actions.add_widget(self.btn_stop)
        root.add_widget(row_actions)

        self.btn_usb = Button(
            size_hint_y=None,
            height="42dp",
            background_color=(0.20, 0.45, 0.78, 1),
            bold=True,
        )
        self.btn_usb.bind(on_release=self.start_usb_backup)
        root.add_widget(self.btn_usb)

        self.progress = ProgressBar(max=1, value=0, size_hint_y=None, height="16dp")
        root.add_widget(self.progress)

        # --- Search ---
        row_search = BoxLayout(size_hint_y=None, height="42dp", spacing="6dp")
        self.txt_search = TextInput(multiline=False)
        self.txt_limit = TextInput(text="20", multiline=False, size_hint_x=None, width="48dp", input_filter="int")
        self.btn_search = Button(size_hint_x=None, width="80dp")
        self.btn_search.bind(on_release=self.start_search)
        row_search.add_widget(self.txt_search)
        row_search.add_widget(self.txt_limit)
        row_search.add_widget(self.btn_search)
        root.add_widget(row_search)

        # --- Log Output ---
        scroll = ScrollView()
        self.lbl_log = Label(
            text="",
            size_hint_y=None,
            halign="left",
            valign="top",
            font_size="13sp",
            padding=("6dp", "6dp"),
        )
        self.lbl_log.bind(texture_size=self.lbl_log.setter("size"))
        self.lbl_log.bind(width=lambda *_: setattr(self.lbl_log, "text_size", (self.lbl_log.width, None)))
        scroll.add_widget(self.lbl_log)
        root.add_widget(scroll)

        self.apply_lang()
        return root

    def t(self, key, **kwargs):
        txt = VERTALINGEN[self.lang].get(key, key)
        return txt.format(**kwargs) if kwargs else txt

    def on_lang_change(self, _spinner, value):
        if value in self.name_to_code:
            self.lang = self.name_to_code[value]
            self.apply_lang()

    def apply_lang(self):
        self.lbl_title.text = self.t("title")
        self.lbl_folder.text = self.t("folder")
        self.lbl_from.text = self.t("from")
        self.lbl_to.text = self.t("to")
        self.btn_dl.text = self.t("start_dl")
        self.btn_stop.text = self.t("stop")
        self.btn_month.text = self.t("btn_month")
        self.btn_today.text = self.t("btn_today")
        self.btn_last_year.text = self.t("btn_last_year")
        self.btn_usb.text = self.t("btn_usb")
        self.txt_search.hint_text = self.t("search_hint")
        self.btn_search.text = self.t("search_btn")

    def toggle_quality(self, *_):
        self.kwaliteit = "hd" if self.kwaliteit == "sd" else "sd"
        self.btn_qual.text = self.kwaliteit.upper()

    def log(self, msg):
        Clock.schedule_once(lambda *_: setattr(self.lbl_log, "text", self.lbl_log.text + msg + "\n"))

    def clear_log(self):
        self.lbl_log.text = ""

    def set_month(self):
        last = calendar.monthrange(VANDAAG.year, VANDAAG.month)[1]
        self.txt_start.text = date(VANDAAG.year, VANDAAG.month, 1).strftime("%Y-%m-%d")
        self.txt_end.text = date(VANDAAG.year, VANDAAG.month, last).strftime("%Y-%m-%d")

    def set_today(self):
        self.txt_start.text = VANDAAG.strftime("%Y-%m-%d")
        self.txt_end.text = VANDAAG.strftime("%Y-%m-%d")

    def set_last_year(self):
        prev = VANDAAG.year - 1
        self.txt_start.text = f"{prev}-01-01"
        self.txt_end.text = f"{prev}-12-31"

    def parse_datum(self, tekst, is_eind=False):
        tekst = tekst.strip()
        if len(tekst) == 4 and tekst.isdigit():
            jaar = int(tekst)
            return date(jaar, 12, 31) if is_eind else date(jaar, 1, 1)
        return datetime.strptime(tekst, "%Y-%m-%d").date()

    def wacht_op_slot(self):
        with self.rate_lock:
            nu = time.monotonic()
            wacht = 0.26 - (nu - self.laatste_start)
            if wacht > 0:
                time.sleep(wacht)
            self.laatste_start = time.monotonic()

    def stop_download(self, *_):
        self.stop_gevraagd = True
        self.log(self.t("log_stop_req"))

    def start_download(self, *_):
        if self.bezig:
            return
        try:
            s_in = self.parse_datum(self.txt_start.text, False)
            e_in = self.parse_datum(self.txt_end.text, True)
        except ValueError:
            self.clear_log()
            self.log("[ERR] YYYY or YYYY-MM-DD")
            return

        start_d = max(s_in, ARCHIEF_START)
        eind_d = min(e_in, VANDAAG)
        if start_d > eind_d:
            return

        self.bezig = True
        self.stop_gevraagd = False
        self.btn_dl.disabled = True
        self.btn_stop.disabled = False
        self.clear_log()
        threading.Thread(target=self.run_download, args=(start_d, eind_d), daemon=True).start()

    def run_download(self, start_d, eind_d):
        doelmap = self.txt_folder.text.strip()
        kwaliteit = self.kwaliteit

        alle_datums = []
        d = start_d
        while d <= eind_d:
            pad = os.path.join(doelmap, d.strftime("%Y"), f"{d.strftime('%Y-%m-%d')}.webp")
            if not os.path.exists(pad):
                alle_datums.append(d)
            d += timedelta(days=1)

        totaal = len(alle_datums)
        self.log(self.t("log_dl_start", start=start_d, end=eind_d, total=totaal))
        Clock.schedule_once(lambda *_: setattr(self.progress, "max", max(1, totaal)))
        Clock.schedule_once(lambda *_: setattr(self.progress, "value", 0))

        klaar = 0
        lock = threading.Lock()

        def download_dag(huidige_datum):
            nonlocal klaar
            if self.stop_gevraagd:
                return
            jaar_str = huidige_datum.strftime("%Y")
            datum_str = huidige_datum.strftime("%Y-%m-%d")
            jaar_map = os.path.join(doelmap, jaar_str)
            os.makedirs(jaar_map, exist_ok=True)
            bestandsnaam = os.path.join(jaar_map, f"{datum_str}.webp")
            url = "https:" + chr(47) * 2 + "garfield.land" + chr(47) + kwaliteit + chr(47) + datum_str

            while not self.stop_gevraagd:
                self.wacht_op_slot()
                try:
                    resp = self.session.get(url, timeout=10)
                    if resp.status_code == 200:
                        with open(bestandsnaam, "wb") as f:
                            f.write(resp.content)
                        self.log(self.t("log_today_ok") if huidige_datum == VANDAAG else f"[OK] {jaar_str}/{datum_str}.webp")
                        break
                    elif resp.status_code == 429:
                        wacht = int(resp.headers.get("Retry-After", 3))
                        self.log(self.t("log_rate_limit", wait=wacht))
                        time.sleep(wacht)
                    elif resp.status_code == 404:
                        self.log(self.t("log_not_found", date=datum_str))
                        break
                    else:
                        self.log(self.t("log_err", code=resp.status_code, date=datum_str))
                        break
                except requests.RequestException:
                    time.sleep(2)

            with lock:
                klaar += 1
                val = klaar
                Clock.schedule_once(lambda *_: setattr(self.progress, "value", val))

        with ThreadPoolExecutor(max_workers=6) as ex:
            ex.map(download_dag, alle_datums)

        self.log(self.t("log_done") if not self.stop_gevraagd else self.t("log_stopped"))
        self.bezig = False
        Clock.schedule_once(lambda *_: setattr(self.btn_dl, "disabled", False))
        Clock.schedule_once(lambda *_: setattr(self.btn_stop, "disabled", True))

    def start_usb_backup(self, *_):
        self.clear_log()
        threading.Thread(target=self.run_usb_backup, daemon=True).start()

    def run_usb_backup(self):
        prev_year = str(date.today().year - 1)
        src_dir = os.path.join(self.txt_folder.text.strip(), prev_year)
        if not os.path.isdir(src_dir):
            self.log(self.t("usb_no_src", src=src_dir))
            return

        usb_root = None
        if os.path.isdir("/storage"):
            for entry in os.listdir("/storage"):
                if entry not in ("emulated", "self") and "-" in entry:
                    candidate = os.path.join("/storage", entry)
                    if os.path.isdir(candidate):
                        usb_root = candidate
                        break

        if not usb_root:
            self.log(self.t("usb_none"))
            return

        dst_dir = os.path.join(usb_root, "Garfs", prev_year)
        os.makedirs(dst_dir, exist_ok=True)
        files = [f for f in os.listdir(src_dir) if f.endswith(".webp")]
        self.log(self.t("usb_copying", year=prev_year, count=len(files), dst=dst_dir))

        for fname in files:
            s = os.path.join(src_dir, fname)
            d = os.path.join(dst_dir, fname)
            if not os.path.exists(d):
                shutil.copy2(s, d)

        self.log(self.t("usb_done", year=prev_year))

    def start_search(self, *_):
        q = self.txt_search.text.strip()
        if not q:
            return
        limiet = int(self.txt_limit.text) if self.txt_limit.text.isdigit() else 20
        limiet = max(1, min(limiet, 50))
        self.clear_log()
        self.log(self.t("log_searching", query=q, limit=limiet))
        threading.Thread(target=self.run_search, args=(q, limiet), daemon=True).start()

    def run_search(self, q, limiet):
        doelmap = self.txt_folder.text.strip()
        url = "https:" + chr(47) * 2 + "garfield.land" + chr(47) + "search?q=" + quote(q) + f"&limit={limiet}"
        try:
            resp = self.session.get(url, timeout=15)
            if resp.status_code == 200:
                res = resp.json().get("results", [])
                if not res:
                    self.log(self.t("log_no_results"))
                else:
                    for i, item in enumerate(res, 1):
                        datum = item.get("date", "unknown")
                        score = round(item.get("similarity", 0) * 100, 1)
                        pad = os.path.join(doelmap, datum[:4], f"{datum}.webp")
                        status = self.t("status_local") if os.path.exists(pad) else self.t("status_remote")
                        self.log(f"{i:2d}. {datum}  ({self.t('log_match')}: {score}%)  [{status}]")
            elif resp.status_code == 429:
                self.log(self.t("log_search_rate"))
            else:
                self.log(self.t("log_err", code=resp.status_code, date=resp.text))
        except requests.RequestException as e:
            self.log(self.t("log_conn_err", err=e))


if __name__ == "__main__":
    GarfieldAndroidApp().run()
