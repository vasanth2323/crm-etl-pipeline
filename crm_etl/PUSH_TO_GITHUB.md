# Push to GitHub - Quick Commands

## Your GitHub Username: vasanth2323

## Step 1: Create Repository on GitHub
1. Go to: https://github.com/new
2. Repository name: `crm-etl-pipeline` (or your preferred name)
3. Choose Public or Private
4. **DO NOT** check "Initialize with README"
5. Click "Create repository"

## Step 2: Add Remote and Push

After creating the repository, run these commands:

```bash
cd C:\Users\ambal\.cursor\crm_etl

# Add remote (replace REPO_NAME with your actual repository name)
git remote add origin https://github.com/vasanth2323/REPO_NAME.git

# Verify remote is added
git remote -v

# Push to GitHub
git push -u origin main
```

## Example Commands

If your repository name is `crm-etl-pipeline`:

```bash
cd C:\Users\ambal\.cursor\crm_etl
git remote add origin https://github.com/vasanth2323/crm-etl-pipeline.git
git push -u origin main
```

## If You Get Authentication Error

If GitHub asks for authentication:
1. Use a Personal Access Token (not password)
2. Generate token at: https://github.com/settings/tokens
3. Select scopes: `repo` (full control of private repositories)
4. Copy the token and use it as password when prompted

## Alternative: Using SSH (if you have SSH keys set up)

```bash
git remote add origin git@github.com:vasanth2323/REPO_NAME.git
git push -u origin main
```

