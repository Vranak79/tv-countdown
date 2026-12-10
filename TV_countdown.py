import sys
import tkinter as tk
import urllib.parse
import urllib.request
import json
from datetime import datetime, timezone, timedelta

NHL_TEAMS = {
    "anaheim ducks": "ANA", "ducks": "ANA", "ana": "ANA", "anaheim": "ANA",
    "boston bruins": "BOS", "bruins": "BOS", "bos": "BOS", "boston": "BOS",
    "buffalo sabres": "BUF", "sabres": "BUF", "buf": "BUF", "buffalo": "BUF",
    "calgary flames": "CGY", "flames": "CGY", "cgy": "CGY", "calgary": "CGY",
    "carolina hurricanes": "CAR", "hurricanes": "CAR", "canes": "CAR", "car": "CAR", "carolina": "CAR", "raleigh": "CAR",
    "chicago blackhawks": "CHI", "blackhawks": "CHI", "hawks": "CHI", "chi": "CHI", "chicago": "CHI",
    "colorado avalanche": "COL", "avalanche": "COL", "avs": "COL", "col": "COL", "colorado": "COL", "denver": "COL",
    "columbus blue jackets": "CBJ", "blue jackets": "CBJ", "jackets": "CBJ", "cbj": "CBJ", "columbus": "CBJ",
    "dallas stars": "DAL", "stars": "DAL", "dal": "DAL", "dallas": "DAL",
    "detroit red wings": "DET", "red wings": "DET", "wings": "DET", "det": "DET", "detroit": "DET",
    "edmonton oilers": "EDM", "oilers": "EDM", "edm": "EDM", "edmonton": "EDM",
    "florida panthers": "FLA", "panthers": "FLA", "cats": "FLA", "fla": "FLA", "florida": "FLA", "sunrise": "FLA",
    "los angeles kings": "LAK", "la kings": "LAK", "kings": "LAK", "lak": "LAK", "los angeles": "LAK", "la": "LAK",
    "minnesota wild": "MIN", "wild": "MIN", "min": "MIN", "minnesota": "MIN", "st paul": "MIN",
    "montreal canadiens": "MTL", "canadiens": "MTL", "habs": "MTL", "mtl": "MTL", "montreal": "MTL",
    "nashville predators": "NSH", "predators": "NSH", "preds": "NSH", "nsh": "NSH", "nashville": "NSH",
    "new jersey devils": "NJD", "devils": "NJD", "njd": "NJD", "new jersey": "NJD", "newark": "NJD",
    "new york islanders": "NYI", "islanders": "NYI", "isles": "NYI", "nyi": "NYI", "long island": "NYI",
    "new york rangers": "NYR", "rangers": "NYR", "nyr": "NYR", "new york": "NYR", "nyc": "NYR",
    "ottawa senators": "OTT", "senators": "OTT", "sens": "OTT", "ott": "OTT", "ottawa": "OTT",
    "philadelphia flyers": "PHI", "flyers": "PHI", "phi": "PHI", "philadelphia": "PHI", "philly": "PHI",
    "pittsburgh penguins": "PIT", "penguins": "PIT", "pens": "PIT", "pit": "PIT", "pittsburgh": "PIT",
    "san jose sharks": "SJS", "sharks": "SJS", "sjs": "SJS", "san jose": "SJS",
    "seattle kraken": "SEA", "kraken": "SEA", "sea": "SEA", "seattle": "SEA",
    "st. louis blues": "STL", "st louis blues": "STL", "blues": "STL", "stl": "STL", "st louis": "STL", "st. louis": "STL",
    "tampa bay lightning": "TBL", "lightning": "TBL", "bolts": "TBL", "tbl": "TBL", "tampa bay": "TBL", "tampa": "TBL",
    "toronto maple leafs": "TOR", "maple leafs": "TOR", "leafs": "TOR", "tor": "TOR", "toronto": "TOR",
    "utah hockey club": "UTA", "utah": "UTA", "uta": "UTA", "salt lake city": "UTA",
    "vancouver canucks": "VAN", "canucks": "VAN", "nucks": "VAN", "van": "VAN", "vancouver": "VAN",
    "vegas golden knights": "VGK", "golden knights": "VGK", "knights": "VGK", "vgk": "VGK", "vegas": "VGK", "las vegas": "VGK",
    "washington capitals": "WSH", "capitals": "WSH", "caps": "WSH", "wsh": "WSH", "washington": "WSH", "dc": "WSH",
    "winnipeg jets": "WPG", "jets": "WPG", "wpg": "WPG", "winnipeg": "WPG"
}

class FloatingHUD(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.configure(bg="#121212")
        
        self.overrideredirect(True)
        try:
            self.attributes("-topmost", True)
        except Exception:
            pass

        self.columns = []
        self.timer_job = None

        self._drag_start_x = 0
        self._drag_start_y = 0
        self.bind("<ButtonPress-1>", self._start_drag)
        self.bind("<B1-Motion>", self._on_drag)

        self.bind("<Button-3>", self._show_context_menu)
        self.context_menu = tk.Menu(self, tearoff=0, bg="#212121", fg="#ffffff", activebackground="#333333")
        self.context_menu.add_command(label="Close Floating Display", command=self.close_hud)

        self.deck_frame = tk.Frame(self, bg="#121212")
        self.deck_frame.pack(fill="both", expand=True)

    def _start_drag(self, event):
        self._drag_start_x = event.x
        self._drag_start_y = event.y

    def _on_drag(self, event):
        deltax = event.x - self._drag_start_x
        deltay = event.y - self._drag_start_y
        x = self.winfo_x() + deltax
        y = self.winfo_y() + deltay
        self.geometry(f"+{x}+{y}")

    def _show_context_menu(self, event):
        self.context_menu.tk_popup(event.x_root, event.y_root)

    def add_show(self, full_title, target_time):
        custom_labels = {
            "the source with kaitlan collins": "KAITLAN",
        }

        cleaned_title = full_title.strip().lower()
        if cleaned_title in custom_labels:
            first_word = custom_labels[cleaned_title]
        else:
            first_word = full_title.strip().split()[0] if full_title.strip() else "Show"

        for col in self.columns:
            if col["title"].lower() == full_title.lower():
                col["target_time"] = target_time
                return

        if self.columns:
            sep = tk.Frame(self.deck_frame, bg="#2d2d2d", width=1)
            sep.pack(side="left", fill="y", pady=6)

        col_frame = tk.Frame(self.deck_frame, bg="#121212", padx=12, pady=6)
        col_frame.pack(side="left", fill="both")
        col_frame.bind("<ButtonPress-1>", self._start_drag)
        col_frame.bind("<B1-Motion>", self._on_drag)
        col_frame.bind("<Button-3>", self._show_context_menu)

        lbl_name = tk.Label(
            col_frame,
            text=first_word.upper(),
            bg="#121212",
            fg="#9e9e9e",
            font=("Segoe UI", 9, "bold")
        )
        lbl_name.pack(side="left", padx=(0, 8))
        lbl_name.bind("<ButtonPress-1>", self._start_drag)
        lbl_name.bind("<B1-Motion>", self._on_drag)

        lbl_timer = tk.Label(
            col_frame,
            text="00h 00m 00s",
            bg="#121212",
            fg="#2e9d52",
            font=("Consolas", 11, "bold")
        )
        lbl_timer.pack(side="left")
        lbl_timer.bind("<ButtonPress-1>", self._start_drag)
        lbl_timer.bind("<B1-Motion>", self._on_drag)

        self.columns.append({
            "title": full_title,
            "target_time": target_time,
            "lbl_timer": lbl_timer
        })

        self.reposition_above_clock()

        if not self.timer_job:
            self._update_loop()

    def reposition_above_clock(self):
        self.update_idletasks()
        w = self.winfo_reqwidth()
        h = self.winfo_reqheight()

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        pos_x = max(0, screen_w - w - 16)
        pos_y = max(0, screen_h - h - 64)

        self.geometry(f"+{pos_x}+{pos_y}")

    def _update_loop(self):
        now = datetime.now(timezone.utc)
        for col in self.columns:
            target = col["target_time"]
            text = TVCountdownApp.format_countdown(target, now)
            if text == "AIRING NOW":
                col["lbl_timer"].config(text=text, fg="#388e3c")
            else:
                col["lbl_timer"].config(text=text, fg="#2e9d52")

        self.reposition_above_clock()
        self.timer_job = self.after(500, self._update_loop)

    def close_hud(self):
        if self.timer_job:
            self.after_cancel(self.timer_job)
            self.timer_job = None
        self.master.hud = None
        self.destroy()


class TVCountdownApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TV countdown")
        self.root.geometry("540x380")
        self.root.minsize(500, 320)
        self.root.configure(bg="#121212")

        self.font_main = ("Segoe UI", 10)
        self.font_bold = ("Segoe UI", 11, "bold")
        self.font_timer = ("Consolas", 28, "bold")
        self.target_time = None
        self.timer_job = None
        self.hud = None

        self._build_ui()

    def _build_ui(self):
        search_frame = tk.Frame(self.root, bg="#1e1e1e", padx=15, pady=15)
        search_frame.pack(fill="x", padx=15, pady=15)

        lbl_prompt = tk.Label(search_frame, text="Enter Show Name:", bg="#1e1e1e", fg="#e0e0e0", font=self.font_bold)
        lbl_prompt.pack(anchor="w", pady=(0, 5))

        entry_box = tk.Frame(search_frame, bg="#1e1e1e")
        entry_box.pack(fill="x")

        self.entry = tk.Entry(entry_box, font=("Segoe UI", 12), bg="#2d2d2d", fg="#ffffff", insertbackground="white", bd=0, relief="flat")
        self.entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.fetch_show_info())
        self.entry.focus()

        btn_search = tk.Button(entry_box, text="Look Up", font=self.font_bold, bg="#0078d4", fg="#ffffff", activebackground="#005a9e", activeforeground="#ffffff", bd=0, padx=15, command=self.fetch_show_info)
        btn_search.pack(side="right")

        self.lbl_show_title = tk.Label(self.root, text="Awaiting Show Search...", bg="#121212", fg="#9e9e9e", font=self.font_bold)
        self.lbl_show_title.pack(pady=(5, 2))

        self.lbl_episode_info = tk.Label(self.root, text="", bg="#121212", fg="#757575", font=self.font_main)
        self.lbl_episode_info.pack(pady=(0, 10))

        timer_container = tk.Frame(self.root, bg="#181818", bd=1, relief="solid")
        timer_container.pack(fill="x", padx=20, pady=5)

        self.lbl_countdown = tk.Label(
            timer_container,
            text="00h 00m 00s",
            bg="#181818",
            fg="#2e9d52",
            font=self.font_timer,
            pady=20
        )
        self.lbl_countdown.pack()

        self.lbl_status = tk.Label(self.root, text="", bg="#121212", fg="#616161", font=("Segoe UI", 9))
        self.lbl_status.pack(pady=10)

    @staticmethod
    def format_countdown(target_time, now):
        delta = target_time - now
        total_seconds = delta.total_seconds()
        if total_seconds <= 0:
            return "AIRING NOW"

        days = delta.days
        seconds = delta.seconds

        years = days // 365
        days %= 365

        months = days // 30
        days %= 30

        weeks = days // 7
        days %= 7

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        parts = []
        if years > 0:
            parts.append(f"{years}y")
        if months > 0:
            parts.append(f"{months}mo")
        if weeks > 0:
            parts.append(f"{weeks}w")
        if days > 0:
            parts.append(f"{days}d")
        parts.append(f"{hours:02d}h")
        parts.append(f"{minutes:02d}m")
        parts.append(f"{secs:02d}s")

        return " ".join(parts)

    def _calculate_next_slot(self, days, time_str, tz_name="America/Toronto"):
        day_map = {
            "Monday": 0, "Tuesday": 1, "Wednesday": 2, "Thursday": 3,
            "Friday": 4, "Saturday": 5, "Sunday": 6
        }
        target_days = [day_map[d] for d in days if d in day_map]
        if not target_days:
            return None

        try:
            hour, minute = map(int, time_str.split(":"))
        except ValueError:
            return None

        # Standard baseline for network broadcast schedules (Eastern Time)
        eastern_tz = timezone(timedelta(hours=-5))
        now_eastern = datetime.now(eastern_tz)
        upcoming_candidates = []

        for day_num in target_days:
            days_ahead = (day_num - now_eastern.weekday()) % 7
            slot = now_eastern.replace(hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=days_ahead)
            if slot <= now_eastern:
                slot += timedelta(days=7)
            upcoming_candidates.append(slot.astimezone(timezone.utc))

        return min(upcoming_candidates)
    def _api_get(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": "WindowsCountdownUtility/1.1"})
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    def _fetch_nhl_game(self, team_code):
        url = f"https://api-web.nhle.com/v1/club-schedule-season/{team_code}/now"
        data = self._api_get(url)
        games = data.get("games", [])
        now_utc = datetime.now(timezone.utc)

        for g in games:
            start_str = g.get("startTimeUTC")
            if not start_str:
                continue
            game_time = datetime.fromisoformat(start_str.replace("Z", "+00:00"))
            if game_time > now_utc:
                away = g.get("awayTeam", {}).get("placeName", {}).get("default", "Away")
                home = g.get("homeTeam", {}).get("placeName", {}).get("default", "Home")
                matchup = f"{away} at {home}"

                broadcasts = g.get("tvBroadcasts", [])
                sn_channels = [b.get("network") for b in broadcasts if "Sportsnet" in b.get("network", "") or "CBC" in b.get("network", "")]
                net_name = ", ".join(sn_channels) if sn_channels else (broadcasts[0].get("network") if broadcasts else "NHL Center Ice")

                return {
                    "name": matchup,
                    "target_time": game_time,
                    "network": f"{net_name} [NHL/CA]",
                    "detail": f"NHL Regular Season: {matchup}"
                }
        return None

    def fetch_show_info(self):
        query = self.entry.get().strip()
        if not query:
            return
# Check if query matches an NHL team
        nhl_code = NHL_TEAMS.get(query.lower())
        if nhl_code:
            game = self._fetch_nhl_game(nhl_code)
            if game:
                self.target_time = game["target_time"]
                self.lbl_show_title.config(text=f"{game['name']} ({game['network']})", fg="#ffffff")
                self.lbl_episode_info.config(text=game["detail"], fg="#bdbdbd")
                local_target = self.target_time.astimezone()
                self.lbl_status.config(text=f"Puck drops: {local_target.strftime('%A, %b %d at %I:%M %p')}")
                self.start_countdown()

                if not self.hud or not self.hud.winfo_exists():
                    self.hud = FloatingHUD(self.root)
                self.hud.add_show(game["name"], self.target_time)

                # Clear text box on successful match
                self.entry.delete(0, tk.END)
                return

        self.lbl_show_title.config(text=f"Searching for '{query}'...", fg="#ffa726")
        self.lbl_episode_info.config(text="")
        self.lbl_status.config(text="")
        self.root.update_idletasks()

        encoded_query = urllib.parse.quote(query)
        search_url = f"https://api.tvmaze.com/search/shows?q={encoded_query}"

        try:
            results = self._api_get(search_url)
            if not results:
                self.lbl_show_title.config(text="Show Not Found", fg="#ef5350")
                self.lbl_episode_info.config(text="Please verify spelling and try again.")
                self.target_time = None
                self.lbl_countdown.config(text="00h 00m 00s", fg="#757575")
                return

            # Check for explicit Canadian broadcasts (CA) first
            selected_show = None
            for item in results:
                show = item.get("show", {})
                net = show.get("network") or show.get("webChannel") or {}
                country = net.get("country", {})
                if country and country.get("code") == "CA":
                    selected_show = show
                    break

            # Fall back cleanly to top global match if no Canadian listing exists
            if not selected_show:
                selected_show = results[0]["show"]

            show_id = selected_show["id"]
            data = self._api_get(f"https://api.tvmaze.com/shows/{show_id}?embed=nextepisode")

            show_name = data.get("name", "Unknown Show")
            network = data.get("network") or data.get("webChannel") or {}
            network_name = network.get("name", "Broadcast")
            country_code = (network.get("country") or {}).get("code", "")
            region_tag = f" [{country_code}]" if country_code else ""

            next_ep = data.get("_embedded", {}).get("nextepisode")

            if next_ep and next_ep.get("airstamp"):
                target_iso = next_ep.get("airstamp")
                self.target_time = datetime.fromisoformat(target_iso)

                ep_name = next_ep.get("name", "")
                ep_season = next_ep.get("season", "")
                ep_num = next_ep.get("number", "")
                detail = f"Next Episode: S{ep_season}E{ep_num} - {ep_name}" if ep_season else ep_name
                self.lbl_episode_info.config(text=detail, fg="#bdbdbd")
            else:
                sched = data.get("schedule", {})
                time_str = sched.get("time")
                days = sched.get("days", [])

                if time_str and days:
                    tz_target = network.get("country", {}).get("timezone", "America/Toronto")
                    self.target_time = self._calculate_next_slot(days, time_str, tz_target)
                    self.lbl_episode_info.config(
                        text=f"Regular Slot: {', '.join(days)} at {time_str} ET",
                        fg="#64b5f6"
                    )
                else:
                    self.lbl_show_title.config(text=f"{show_name}{region_tag}", fg="#ffffff")
                    self.lbl_episode_info.config(text="No upcoming air dates found for this program.", fg="#ef5350")
                    self.lbl_countdown.config(text="00h 00m 00s", fg="#757575")
                    self.target_time = None
                    return

            self.lbl_show_title.config(text=f"{show_name} ({network_name}{region_tag})", fg="#ffffff")
            local_target = self.target_time.astimezone()
            self.lbl_status.config(text=f"Airs locally: {local_target.strftime('%A, %b %d at %I:%M %p')}")

            self.start_countdown()

            if not self.hud or not self.hud.winfo_exists():
                self.hud = FloatingHUD(self.root)
            self.hud.add_show(show_name, self.target_time)

        except urllib.error.HTTPError as e:
            self.lbl_show_title.config(text=f"API Error ({e.code})", fg="#ef5350")
            self.target_time = None
            self.lbl_countdown.config(text="00h 00m 00s", fg="#757575")
        except Exception as e:
            self.lbl_show_title.config(text="Connection Error", fg="#ef5350")
            self.lbl_episode_info.config(text=str(e))
            self.target_time = None
            self.lbl_countdown.config(text="00h 00m 00s", fg="#757575")

    def start_countdown(self):
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
        self._update_loop()

    def _update_loop(self):
        if not self.target_time:
            return

        now = datetime.now(timezone.utc)
        text = self.format_countdown(self.target_time, now)

        if text == "AIRING NOW":
            self.lbl_countdown.config(text="00h 00m 00s", fg="#29b6f6")
            self.lbl_status.config(text="Program is currently airing or has ended!", fg="#29b6f6")
            return

        self.lbl_countdown.config(text=text, fg="#2e9d52")
        self.timer_job = self.root.after(500, self._update_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = TVCountdownApp(root)
    root.mainloop()