# EchoForge - itch.io Deployment Guide

## Quick Deploy (5 minutes)

Your executable is ready at: `dist/EchoForge-API.exe`

### Step 1: Go to itch.io Dashboard
1. Open https://itch.io/dashboard
2. Find your **EchoForge** project
3. Click **Edit project**

### Step 2: Upload Executable
1. Scroll to **Uploads** section
2. Click **Upload files**
3. Select: `C:\Users\Owner\EchoForge\dist\EchoForge-API.exe`
4. Wait for upload to complete

### Step 3: Configure Upload
1. Set **Display name**: `EchoForge - Legion Battle Simulator`
2. Under **Kind of project**:
   - ✓ Select: **Windows executable**
   - ✓ Check: "This file will be played in the browser" (if embedding)
3. Set as **Default upload** (toggle on)

### Step 4: Publish
1. Click **Save & publish** button
2. Your game is now live!

---

## Verify Deployment

1. Go to your game page: https://itch.io/game/echoforge
2. Look for **Play in browser** button
3. Click and test the game works

---

## Future Updates

When you rebuild:
```bash
cd C:\Users\Owner\EchoForge
setup.bat
```

Then:
1. Go to itch.io dashboard
2. Upload new `dist/EchoForge-API.exe`
3. itch.io automatically updates existing players

---

## Troubleshooting

**Game doesn't run on itch.io:**
- Ensure "Windows executable" is selected
- Make sure file is `EchoForge-API.exe` (not a folder)
- Try uploading as a `.zip` file instead

**Game freezes or crashes:**
- Run locally first: `dist\EchoForge-API.exe`
- Check that port 5000 is available
- Review build logs in `build/build/warn-build.txt`
