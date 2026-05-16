# Hajj 931 — registrant search (Streamlit)

Search console for **Female 931.xlsx** and **Male 931.xlsx**: filters, full-text search across columns, counts, CSV export.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Or on Windows: double-click `run_search.bat`.

## Push to GitHub (Git Bash)

Remote for this project: **[github.com/salmantariq63/Hajj-931](https://github.com/salmantariq63/Hajj-931)**.

```bash
cd /c/Users/Admin/Desktop/Hajj-931

git status
git branch
git log --oneline -3

git remote add origin https://github.com/salmantariq63/Hajj-931.git
git remote -v

git push -u origin main
```

If `origin` already exists but points elsewhere:

```bash
git remote set-url origin https://github.com/salmantariq63/Hajj-931.git
git remote -v
git push -u origin main
```

## Deploy

### Streamlit Community Cloud (recommended)

Deploy **only from the website**, wired to GitHub—not from an IDE “Deploy” that uses a local folder Streamlit cannot see.

1. Confirm the code is on GitHub: [salmantariq63/Hajj-931](https://github.com/salmantariq63/Hajj-931) (branch **`main`**, file **`app.py`** visible).
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. **Create app** (or **New app**) → **Repository**: choose **`salmantariq63/Hajj-931`** from the GitHub list → **Branch** `main` → **Main file path** `app.py` → **Deploy**.
4. If you see **“Unable to deploy” / “not connected to a remote GitHub repository”**, you started deploy from a local-only flow. Cancel that, go back to step 2, and create the app by **selecting the GitHub repo** as above (do not rely on a disconnected local workspace).
5. If the repo is **private**: Community Cloud → **Settings → Linked accounts** → allow access to private repositories (GitHub will ask for extra permissions).

### Render (alternative)

1. Open [Render](https://render.com) → New **Web Service** → connect the GitHub repo.
2. Use **Build command:** `pip install -r requirements.txt`  
   **Start command:** `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless true`  
   Or use the included `render.yaml` with a **Blueprint** deploy.

## Data notice

The Excel files contain personal data. Keep the GitHub repository **private** unless you accept public exposure of that data, and restrict who can open the deployed app URL.
