# EchoForge Build & Deployment Guide

## Quick Start - Build Executable (5 minutes)

### Step 1: Pull Latest Changes
```bash
cd C:\Users\Owner\OneDrive\ -\ San\ Diego\ State\ University\ (SDSU.EDU)\Documents\EchoForge
git pull origin main
```

### Step 2: Install Dependencies
```bash
python -m pip install -r requirements.txt
```

### Step 3: Build Executable
```bash
python -m PyInstaller build.spec
```

Your executable will be in the `dist/` folder: `EchoForge-API.exe`

---

## Troubleshooting PyInstaller Errors

### Error: "Script file 'echoforge_api.py' does not exist"
**Solution:** Make sure you're in the correct directory before running PyInstaller:
```bash
cd C:\Users\Owner\OneDrive\ -\ San\ Diego\ State\ University\ (SDSU.EDU)\Documents\EchoForge
ls  # Check that echoforge_api.py exists
python -m PyInstaller build.spec
```

### Error: "No module named PyInstaller"
**Solution:** Reinstall PyInstaller:
```bash
python -m pip install --upgrade pyinstaller
```

### Error: "ModuleNotFoundError: No module named 'flask'"
**Solution:** Install dependencies from requirements.txt:
```bash
python -m pip install -r requirements.txt
```

---

## Testing the Executable

1. Navigate to `dist/` folder
2. Double-click `EchoForge-API.exe`
3. Open browser to `http://localhost:5000`
4. Test the battle simulator interface

---

## Deploying to itch.io

### Step 1: Prepare Build
```bash
# Create a release folder
mkdir releases
cd dist
# Copy executable
cp EchoForge-API.exe ../releases/
```

### Step 2: Create itch.io Release
1. Go to https://itch.io/dashboard
2. Select "EchoForge" project
3. Click "Edit project"
4. Under "Uploads", upload `EchoForge-API.exe`
5. Set upload as the default executable
6. Check "This file will be played in the browser" (if using itch embed)
7. Publish

### Step 3: Link GitHub Auto-Deploy (Future)
Set up GitHub Actions to automatically build and deploy on each push (see `.github/workflows/build.yml`)

---

## File Structure

```
EchoForge/
├── echoforge_api.py          # Main Flask API
├── Echo_battle.py             # Battle simulation engine
├── build.spec                 # PyInstaller configuration
├── requirements.txt           # Python dependencies
├── website/
│   ├── index.html            # Web UI
│   └── styles.css            # Styling
├── dist/
│   └── EchoForge-API.exe      # Final executable
└── README.md
```

---

## Next Steps

- [ ] Build executable locally
- [ ] Test executable (run & visit http://localhost:5000)
- [ ] Upload to itch.io
- [ ] Create GitHub Actions workflow for auto-deployment
- [ ] Add logo/branding assets
- [ ] Write launch announcement
