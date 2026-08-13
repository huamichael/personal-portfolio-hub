from fastapi import FastAPI, HTTPException
import httpx

app = FastAPI()

# Replace this with your exact GitHub username
GITHUB_USERNAME = "huamichael"

@app.get("/")
def read_root():
    return {"message": "Welcome to Michael's Dynamic Portfolio Hub Backend!"}

@app.get("/api/projects")
async def get_live_projects():
    url = f"https://api.github.com/users/{GITHUB_USERNAME}/repos"
    
    # Safely dispatch an asynchronous HTTP GET request to GitHub's public API
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers={"User-Agent": "FastAPI-Portfolio"})
            
            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail="Failed to fetch data from GitHub")
                
            repos = response.json()
            
            # Map out and filter precisely the information we want to display
            project_list = []
            for repo in repos:
                project_list.append({
                    "name": repo.get("name"),
                    "description": repo.get("description"),
                    "language": repo.get("language"),
                    "stars": repo.get("stargazers_count"),
                    "url": repo.get("html_url")
                })
                
            return project_list
            
        except httpx.RequestError as exc:
            raise HTTPException(status_code=500, detail=f"Network error: {exc}")
