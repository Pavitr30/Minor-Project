# Complete Windows Guide: Starting and Stopping Docker & Steganography Project

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Starting Docker Desktop](#starting-docker-desktop)
3. [Starting the Project](#starting-the-project)
4. [Stopping the Project](#stopping-the-project)
5. [Stopping Docker Desktop](#stopping-docker-desktop)
6. [Quick Commands Reference](#quick-commands-reference)
7. [Troubleshooting](#troubleshooting)

---

## 🔧 Prerequisites

Before starting, make sure you have:
- ✅ Docker Desktop installed on Windows
- ✅ This project folder accessible
- ✅ Windows PowerShell or Command Prompt

---

## 🚀 Starting Docker Desktop

### Method 1: Using Start Menu (Easiest)

**Step 1:** Click the **Windows Start** button (bottom-left corner)

**Step 2:** Type `Docker Desktop` in the search bar

**Step 3:** Click on **"Docker Desktop"** from the search results

**Step 4:** Wait for Docker Desktop to start (you'll see a whale icon in the system tray)

**Step 5:** Wait until you see "Docker Desktop is running" notification (usually takes 30-60 seconds)

**Step 6:** Verify Docker is running:
   - Look for the Docker whale icon in the system tray (bottom-right corner)
   - The icon should be steady (not animated) when Docker is ready
   - If the icon is animated, Docker is still starting - wait a bit more

### Method 2: Using Command Line

**Step 1:** Press `Windows Key + R` to open Run dialog

**Step 2:** Type `cmd` and press Enter (or use PowerShell)

**Step 3:** Run this command:
```bash
start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
```

**Step 4:** Wait for Docker Desktop to start (check system tray)

### Method 3: Using File Explorer

**Step 1:** Open File Explorer

**Step 2:** Navigate to: `C:\Program Files\Docker\Docker\`

**Step 3:** Double-click `Docker Desktop.exe`

**Step 4:** Wait for Docker to start

---

## 🎯 Starting the Project

### Step-by-Step Instructions

**Step 1:** Open PowerShell or Command Prompt

**Option A - Using Start Menu:**
   - Click Windows Start button
   - Type `PowerShell` or `cmd`
   - Click on "Windows PowerShell" or "Command Prompt"

**Option B - Using Run Dialog:**
   - Press `Windows Key + R`
   - Type `powershell` or `cmd`
   - Press Enter

**Step 2:** Navigate to your project folder

```powershell
cd D:\MinorProject\Minor-Project
```

**Note:** Replace `D:\MinorProject\Minor-Project` with your actual project path if different.

**Step 3:** Verify Docker is running

```powershell
docker --version
```

You should see something like: `Docker version 24.x.x, build xxxxx`

If you get an error, Docker Desktop is not running - go back to [Starting Docker Desktop](#starting-docker-desktop).

**Step 4:** Check if containers are already running (optional)

```powershell
docker-compose ps
```

**Step 5:** Start the project

```powershell
docker-compose up -d
```

**What this does:**
- `docker-compose up` - Starts all services defined in docker-compose.yml
- `-d` - Runs in detached mode (background), so you can continue using the terminal

**Step 6:** Wait for containers to start (usually 10-30 seconds)

**Step 7:** Verify the project is running

```powershell
docker-compose ps
```

You should see:
```
NAME                     STATUS
steganography-backend    Up X seconds
steganography-frontend   Up X seconds
```

**Step 8:** Access the application

- **Frontend (Web Interface):** Open browser and go to: http://localhost:3000
- **Backend API:** http://localhost:5000

---

## 🛑 Stopping the Project

### Method 1: Stop Containers (Keeps Docker Running)

**Step 1:** Open PowerShell or Command Prompt

**Step 2:** Navigate to project folder

```powershell
cd D:\MinorProject\Minor-Project
```

**Step 3:** Stop the containers

```powershell
docker-compose down
```

**What this does:**
- Stops all running containers
- Removes the containers
- Keeps Docker Desktop running

**Step 4:** Verify containers are stopped

```powershell
docker-compose ps
```

You should see: `No containers found` or empty output.

### Method 2: Stop and Remove Everything (Including Volumes)

If you want to completely clean up:

```powershell
docker-compose down -v
```

**Warning:** This removes volumes, so any uploaded files in the containers will be deleted (but files in your local `uploads` and `outputs` folders are safe).

---

## 🔴 Stopping Docker Desktop

### Method 1: Using System Tray (Easiest)

**Step 1:** Find the Docker whale icon in the system tray (bottom-right corner, near the clock)

**Step 2:** Right-click on the Docker icon

**Step 3:** Click **"Quit Docker Desktop"**

**Step 4:** Confirm by clicking **"Quit"** in the popup dialog

**Step 5:** Wait for Docker to shut down (the icon will disappear)

### Method 2: Using Task Manager

**Step 1:** Press `Ctrl + Shift + Esc` to open Task Manager

**Step 2:** Click on the **"Processes"** tab

**Step 3:** Find **"Docker Desktop"** in the list

**Step 4:** Right-click on it

**Step 5:** Click **"End task"**

### Method 3: Using Command Line

**Step 1:** Open PowerShell as Administrator

**Option:** Right-click on PowerShell and select "Run as Administrator"

**Step 2:** Run this command:

```powershell
Stop-Process -Name "Docker Desktop" -Force
```

---

## 📝 Quick Commands Reference

### Starting Everything

```powershell
# 1. Start Docker Desktop (use Start Menu method above)
# 2. Navigate to project
cd D:\MinorProject\Minor-Project

# 3. Start project
docker-compose up -d

# 4. Check status
docker-compose ps
```

### Stopping Everything

```powershell
# 1. Stop project
cd D:\MinorProject\Minor-Project
docker-compose down

# 2. Stop Docker Desktop (use System Tray method above)
```

### Useful Commands

```powershell
# View running containers
docker-compose ps

# View logs (see what's happening)
docker-compose logs

# View logs for specific service
docker-compose logs backend
docker-compose logs frontend

# Restart containers
docker-compose restart

# Rebuild and restart (after code changes)
docker-compose up --build -d

# Stop and remove everything
docker-compose down

# View Docker Desktop status
docker info
```

---

## 🔍 Troubleshooting

### Problem: "Docker daemon is not running"

**Solution:**
1. Make sure Docker Desktop is started (see [Starting Docker Desktop](#starting-docker-desktop))
2. Wait 1-2 minutes after starting Docker Desktop
3. Check system tray for Docker icon
4. Try restarting Docker Desktop

### Problem: "Port 3000 is already in use" or "Port 5000 is already in use"

**Solution:**
1. Find what's using the port:
   ```powershell
   netstat -ano | findstr :3000
   netstat -ano | findstr :5000
   ```
2. Stop the process using that port, OR
3. Change ports in `docker-compose.yml`:
   ```yaml
   ports:
     - "3001:80"  # Change 3000 to 3001
     - "5001:5000"  # Change 5000 to 5001
   ```

### Problem: "Cannot connect to Docker daemon"

**Solution:**
1. Make sure Docker Desktop is running
2. Restart Docker Desktop
3. Run PowerShell as Administrator and try again

### Problem: Containers keep restarting

**Solution:**
1. Check logs:
   ```powershell
   docker-compose logs
   ```
2. Look for error messages
3. Try rebuilding:
   ```powershell
   docker-compose down
   docker-compose up --build -d
   ```

### Problem: "docker-compose: command not found"

**Solution:**
1. Make sure Docker Desktop is installed
2. Docker Desktop includes docker-compose
3. Try using `docker compose` (without hyphen) instead:
   ```powershell
   docker compose up -d
   docker compose down
   ```

### Problem: Frontend/Backend not accessible in browser

**Solution:**
1. Check if containers are running:
   ```powershell
   docker-compose ps
   ```
2. Check logs for errors:
   ```powershell
   docker-compose logs backend
   docker-compose logs frontend
   ```
3. Make sure you're using the correct URL:
   - Frontend: http://localhost:3000
   - Backend: http://localhost:5000/health

### Problem: Changes to code not reflecting

**Solution:**
Rebuild the containers:
```powershell
docker-compose down
docker-compose up --build -d
```

---

## 📋 Daily Workflow Example

### Starting Your Work Session

1. **Start Docker Desktop** (via Start Menu)
2. **Wait 30-60 seconds** for Docker to be ready
3. **Open PowerShell**
4. **Navigate to project:**
   ```powershell
   cd D:\MinorProject\Minor-Project
   ```
5. **Start project:**
   ```powershell
   docker-compose up -d
   ```
6. **Open browser:** http://localhost:3000
7. **Start working!**

### Ending Your Work Session

1. **Stop project:**
   ```powershell
   cd D:\MinorProject\Minor-Project
   docker-compose down
   ```
2. **Stop Docker Desktop** (right-click system tray icon → Quit)
3. **Done!**

---

## 💡 Tips

1. **Keep Docker Desktop running** if you're actively developing - it's faster than starting/stopping repeatedly

2. **Use `docker-compose ps`** to quickly check if your project is running

3. **Check logs** if something isn't working:
   ```powershell
   docker-compose logs -f
   ```
   (Press `Ctrl+C` to exit log view)

4. **Save your project path** - Create a shortcut or bookmark to your project folder for easy access

5. **Docker Desktop uses resources** - If you're not using Docker, it's fine to stop it to save system resources

---

## 🆘 Getting Help

If you encounter issues:

1. Check the logs: `docker-compose logs`
2. Verify Docker is running: `docker info`
3. Check container status: `docker-compose ps`
4. Try restarting: `docker-compose restart`
5. Rebuild if needed: `docker-compose up --build -d`

---

## ✅ Quick Checklist

**Starting:**
- [ ] Docker Desktop is running (check system tray)
- [ ] Opened PowerShell/Command Prompt
- [ ] Navigated to project folder
- [ ] Ran `docker-compose up -d`
- [ ] Verified with `docker-compose ps`
- [ ] Opened http://localhost:3000 in browser

**Stopping:**
- [ ] Ran `docker-compose down` in project folder
- [ ] Quit Docker Desktop (if not needed)
- [ ] Verified containers stopped with `docker-compose ps`

---

**That's it! You're all set to work with Docker on Windows! 🎉**

