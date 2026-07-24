# YouTube Auto Upload Agent (4 Channels)

## Ek asal "install karke use karo" software chahiye? (Windows)

Ye do steps mein ban jata hai — pehla step ek standalone `.exe` banata
hai, doosra step usse ek asal Windows installer (Setup wizard,
Start Menu shortcut, Desktop icon, Control Panel se uninstall) mein
badal deta hai.

### Step 1 -- Standalone .exe banao
1. Is poori folder ko apne Windows computer pe copy karo
2. Agar Python nahi hai to pehle https://python.org se install karo
   (**"Add Python to PATH"** checkbox zaroor tick karna)
3. Folder ke andar **`build_exe.bat`** file pe **double-click** karo
4. Ye khud sab kuch install karke `dist\YTAutoUploader.exe` bana dega
   (5-10 minute lag sakte hain, ek baar ka kaam hai)

### Step 2 -- Asal Installer banao (Setup.exe)
1. Agar pehli baar kar rahe ho: Inno Setup (free tool) install karo
   -> https://jrsoftware.org/isdl.php (ek baar ka kaam)
2. Folder ke andar **`build_installer.bat`** pe **double-click** karo
3. Ye `installer_output\YTAutoUploader_Setup.exe` bana dega

Bas -- **`YTAutoUploader_Setup.exe`** hi wo asal software installer hai.
Isko double-click karoge to bilkul normal software jaisa wizard khulega
(Next -> Next -> Install), Start Menu mein shortcut ban jayega, chaho to
Desktop icon bhi, aur Control Panel -> "Add or Remove Programs" se
uninstall bhi ho sakega. Isi file ko doston/team ke sath share kar sakte
ho -- unhe Python ya koi build step nahi karna padega, seedha install
karenge aur "YouTube Auto Upload Agent" Start Menu se khol lenge.

**Zaroori:** installer bann jaane ke baad bhi `ffmpeg` system mein
installed hona chahiye (ye bundle nahi hota) -- Windows pe
https://ffmpeg.org/download.html se download karke PATH mein add karo, ya
`winget install ffmpeg` chalao (Windows 10/11).

Software khud API keys nahi laata -- pehli baar chalane par GUI ke Setup
tab se apni Anthropic/xAI keys aur `client_secret.json` set karni hongi
(ek baar ka kaam, phir save rehta hai, installed folder ke andar).

---

## Seedha Python se chalana (bina .exe ke)

**Sabse aasan tareeka: GUI app.** Terminal commands yaad rakhne ki zaroorat
nahi — har feature ka apna button hai.

```
python gui_app.py
```

Isse ek window khulega 3 tabs ke saath:
1. **Setup** — API keys set karo, client_secret.json select karo, har channel login karo
2. **Text-to-Video** — script likho, button dabao, video khud ban ke upload ho jayegi
3. **Upload Existing Video** — apni video file select karo, button dabao, upload ho jayegi

Neeche ek **Log panel** hai jo har step ka progress dikhata hai.

(Terminal se command-line use karna hai to neeche B/A wale commands bhi
kaam karte hain — GUI inhi scripts ko button ke peeche chalata hai.)

## Setup (ek baar karna hai)

### 1. Google Cloud Console (YouTube API)
1. https://console.cloud.google.com pe jao
2. Naya project banao
3. **APIs & Services → Library** → "YouTube Data API v3" → Enable
4. **APIs & Services → OAuth consent screen** → External → app details bharo
   → Test users mein apne 4 channels ke Google accounts ka email add karo
5. **APIs & Services → Credentials → Create Credentials → OAuth client ID**
   → Application type: **Desktop app** → Create
6. JSON download karo, is folder mein `client_secret.json` naam se save karo

### 2. Anthropic API key (title/description/scene-planning ke liye)
Terminal mein set karo:
```
export ANTHROPIC_API_KEY="your-key-here"
```
(console.anthropic.com se key milegi)

### 3. xAI (Grok) API key — sirf text-to-video (`generate_and_upload.py`) ke liye
```
export XAI_API_KEY="your-key-here"
```
(console.x.ai se milegi. **Ye FREE nahi hai** — video generation ~$0.07/second
ka paid API hai. Free tier xAI ne March 2026 mein hata diya tha. Ek 2 minute
ki video ≈ 24 clips × 5 sec = 120 sec generation ≈ $8-9 ki lagat aa sakti hai
— apna budget account mein pehle se add karo.)

### 4. Python packages install karo
```
pip install -r requirements.txt
```
`ffmpeg` bhi chahiye system mein (Whisper aur moviepy dono ke liye):
Mac → `brew install ffmpeg`, Windows → ffmpeg.org se download,
Linux → `sudo apt install ffmpeg`

GUI ke liye `tkinter` chahiye — Mac/Windows Python mein already hota hai.
Linux pe agar `python gui_app.py` chalane par "No module named tkinter"
error aaye to: `sudo apt install python3-tk`

### 5. Har channel ko login karwao
Har channel alag Google account/brand account ho sakta hai. Pehli baar jab
kisi channel ke liye script chalao ge, browser khulega — us channel wale
account se login karke permission do. Uske baad token save ho jayega,
dobara login nahi karna padega.

## Use karna

### A) Text-to-Video (poori video AI banaye)
1. Isi folder mein `script.txt` naam ki file banao, usmein apna video ka
   poora text/script likh do (jis language mein chaho)
2. Chalao:
```
python generate_and_upload.py channel1
```
Ye khud: text ko scenes mein todega → har scene Grok se 5-sec clip
banayega → sab clips jodega → gTTS se narration overlay karega →
thumbnail + title/description banayega → **private** upload karega.

Seedha public karna hai to:
```
python generate_and_upload.py channel1 --publish
```

### B) Sirf Upload (video already ready hai)
```
python main.py my_video.mp4 channel1
```
- Ye video ko **private** upload karega (safe default) — YouTube Studio mein
  jaake check karke khud publish karo.
- Seedha public: `python main.py my_video.mp4 channel1 --publish`

`channel1` ko `channel2`, `channel3`, `channel4` se replace karke baaki
channels ke liye chalao (`channels_config.py` mein apne 4 channels ki
details set karo — niche, tags, category).

## Files
- `build_exe.bat` — Step 1: standalone `dist\YTAutoUploader.exe` banata hai
- `build_installer.bat` — Step 2: usse asal `Setup.exe` installer mein badalta hai (Inno Setup chahiye)
- `installer.iss` — Inno Setup script jo installer.bat use karta hai (wizard, shortcuts, uninstaller define karta hai)
- `assets/icon.ico` — software ka icon (.exe aur installer dono mein use hota hai)
- `gui_app.py` — GUI app source — har feature ka button
- `paths.py` — .exe aur script dono mode mein sahi file location dhoondta hai
- `config_manager.py` — API keys ko `.env` file mein save/load karta hai (GUI use karta hai)
- `auth.py` — har channel ka OAuth login/token handle karta hai
- `scene_planner.py` — text ko AI se visual scenes + narration mein todta hai
- `video_generator.py` — Grok Imagine Video API se 5-sec clips banata hai
- `audio_generator.py` — gTTS se har scene ka narration audio banata hai
- `video_assembler.py` — clips + audio ko final video mein jodta hai
- `content_generator.py` — video transcribe + AI se title/description (path B ke liye)
- `thumbnail_generator.py` — video se thumbnail banata hai
- `uploader.py` — YouTube pe actual upload karta hai
- `channels_config.py` — apne 4 channels ki settings
- `generate_and_upload.py` — text-to-video wala command-line script (GUI isko call karta hai)
- `main.py` — sirf-upload wala command-line script (GUI isko call karta hai)

## Important Notes
- Google app "unverified" rahega jab tak verify na karwao (100 users tak
  test mode mein chal sakta hai — 4 channels ke liye kaafi hai)
- Har video upload se pehle transcript/title check kar lena — AI kabhi kabhi
  galat ya generic content bana sakta hai
- `privacy_status="private"` default hai taake galti se kuch public na ho jaye
- **Cost warning:** Grok Imagine Video FREE nahi hai — ~$0.07/second. Ek
  video banane se pehle andaza laga lo (scenes × 5 sec × $0.07). Zyada
  scenes = zyada cost, isliye chote/2-3 min scripts se shuru karo.
- Grok se generate hui video AI-generated hai — YouTube ka policy hai ke
  AI-generated content ko disclose karna zaroori hai (upload karte waqt
  YouTube Studio mein "Altered or synthetic content" toggle "Yes" karna)
- Har scene independently generate hoti hai, isliye characters/objects ka
  look thoda inconsistent ho sakta hai scene se scene — visual_prompt mein
  consistent style/description dena helpful hota hai
