# ☕ Caffy - Dein Kaffee-Assistent Webseite

Eine wunderschöne Coffee-Themed Webseite mit interaktivem Kaffee-Assistenten!

## 🎨 Features

- **Coffee-Bean Background**: Animierter Hintergrund mit Kaffeebohnen-Muster
- **Interaktives Icon**: Klickbarer Kaffee-Becher mit AI-Sparkles (☕✨)
  - Hover-Effekt: Vergrößert sich und wird beleuchtet
  - Click-Effekt: Öffnet ein Modal-Fenster
- **Caffy Assistent**: KI-gesteuerter Kaffee-Assistent
  - Benutzer können Ihre Kaffee-Vorlieben beschreiben
  - Caffy schlägt die besten Kaffees vor basierend auf:
    - Geschmacksprofil (mild, fruchtig, würzig, etc.)
    - Herkunftsland
    - Spezielle Eigenschaften
- **Responsive Design**: Funktioniert auf Desktop, Tablet und Mobile
- **Deutsche Sprache**: Vollständig in Deutsch

## 📁 Struktur

```
/Users/spoke/Masterschool/AI_Project/
├── app.py                    # Flask-Backend
├── templates/
│   └── index.html           # Haupt-HTML mit allen Elementen
├── static/
│   ├── style.css            # CSS-Styling und Animationen
│   └── script.js            # JavaScript für Interaktivität
├── coffees.json             # Kaffee-Daten
└── data/coffee_brief/       # Generierte PDF-Dateien
```

## 🚀 Installation und Start

### 1. Abhängigkeiten installieren (falls noch nicht geschehen)
```bash
cd /Users/spoke/Masterschool/AI_Project
./.venv/bin/pip install flask
```

### 2. App starten
```bash
./.venv/bin/python app.py
```

### 3. Im Browser öffnen
```
http://localhost:5000
```

## 💻 Bedienung

1. **Starten**: App im Browser öffnen
2. **Kaffee-Icon klicken**: Der ☕✨ Button in der Mitte öffnet das Modal
3. **Prompt eingeben**: Beschreiben Sie, welchen Kaffee Sie suchen
   - z.B.: "Ich möchte einen milden Kaffee mit fruchtigen Noten"
4. **Senden**: Klick auf "Los geht's! ☕"
5. **Ergebnis**: Caffy schlägt passende Kaffees vor!

## 🎨 Design-Highlights

- **Farben**: Coffee-Brown (#6F4E37), Cream (#f4e4c1), Bronze (#d4a574)
- **Animationen**:
  - Floating Background
  - Bounce-Animation auf dem Kaffee-Icon
  - Sparkle-Effekt auf den Sternen
  - Smooth Transitions und Hover-Effekte
- **Effekte**: Glow, Blur, Shadow beim Hover
- **Typographie**: Moderne, lesbare Schriften

## 🔧 Anpassungen

### CSS bearbeiten
Alle Styles sind in `static/style.css` - Farben, Größen und Animationen können hier angepasst werden.

### JavaScript bearbeiten
Interaktivität und Form-Handling in `static/script.js`.

### Backend anpassen
Kaffee-Matching-Logik in `app.py` - die `find_matching_coffees()` Funktion kann erweitert werden.

## 📝 Cookies

Die App nutzt die in `coffees.json` gespeicherten Kaffeedaten. Diese können mit `coffee.py` aktualisiert werden.

## 🌐 Browser-Kompatibilität

- Chrome/Chromium ✅
- Firefox ✅
- Safari ✅
- Edge ✅

## 📱 Responsive

- Desktop (1200px+)
- Tablet (768px - 1200px)
- Mobile (< 768px)

Genießen Sie Ihre Kaffee-Reise mit Caffy! ☕✨
