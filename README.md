# Hajj 931 — registrant search (Streamlit)

Search console for **Female 931.xlsx** and **Male 931.xlsx**: filters, full-text search across columns, counts, CSV export.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Or on Windows: double-click `run_search.bat`.

## Push to GitHub

Git is initialized and the first commit is already created in this folder.

**Option A — GitHub CLI (fastest)**  
Install [GitHub CLI](https://cli.github.com/) if needed, then in PowerShell:

```powershell
cd "C:\Users\Admin\Desktop\Hajj-931"
gh auth login
.\Push-ToGitHub.ps1
```

By default the script creates a **private** repo named `hajj-931` and pushes `main`. To use another name: `.\Push-ToGitHub.ps1 -RepoName "my-hajj-app"`.

**Option B — GitHub website**  
Create a new empty repository (no README) on GitHub, then:

```powershell
cd "C:\Users\Admin\Desktop\Hajj-931"
git remote add origin https://github.com/YOUR_USER/YOUR_REPO.git
git push -u origin main
```

## Deploy

### Streamlit Community Cloud (recommended)

1. Push this repo to GitHub (already set up if you cloned from GitHub).
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. **Create app** → pick this repository → branch `main` → main file **`app.py`** → Deploy.
4. If the repo is **private**: in Community Cloud go to **Settings → Linked accounts** and grant access to private repositories (GitHub will ask for extra permissions).

### Render (alternative)

1. Open [Render](https://render.com) → New **Web Service** → connect the GitHub repo.
2. Use **Build command:** `pip install -r requirements.txt`  
   **Start command:** `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless true`  
   Or use the included `render.yaml` with a **Blueprint** deploy.

## Data notice

The Excel files contain personal data. Keep the GitHub repository **private** unless you accept public exposure of that data, and restrict who can open the deployed app URL.
