import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_health_check_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert "integrations" in data
        assert "openalex" in data["integrations"]
        assert "tinyfish" in data["integrations"]

@pytest.mark.asyncio
async def test_auth_login_and_me():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Login with seeded scientific user
        login_resp = await client.post("/api/auth/login", json={
            "email": "researcher@jatayu.ai",
            "password": "jatayu2025"
        })
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]
        assert token

        # Query /me
        me_resp = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me_resp.status_code == 200
        user_data = me_resp.json()
        assert user_data["email"] == "researcher@jatayu.ai"

        # Check settings status
        settings_resp = await client.get("/api/settings/status", headers={"Authorization": f"Bearer {token}"})
        assert settings_resp.status_code == 200
        s_data = settings_resp.json()
        assert "tinyfish_configured" in s_data
        assert s_data["openalex_active"] is True

@pytest.mark.asyncio
async def test_projects_and_papers_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login_resp = await client.post("/api/auth/login", json={
            "email": "researcher@jatayu.ai",
            "password": "jatayu2025"
        })
        token = login_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # List projects
        projects_resp = await client.get("/api/projects", headers=headers)
        assert projects_resp.status_code == 200
        projects = projects_resp.json()
        assert len(projects) >= 1
        project_id = projects[0]["id"]

        # List papers for project
        papers_resp = await client.get(f"/api/projects/{project_id}/papers", headers=headers)
        assert papers_resp.status_code == 200
        papers = papers_resp.json()
        assert len(papers) >= 1
        assert "title" in papers[0]

        # List gaps for project
        gaps_resp = await client.get(f"/api/projects/{project_id}/gaps", headers=headers)
        assert gaps_resp.status_code == 200
        gaps = gaps_resp.json()
        assert len(gaps) >= 1
        assert "category" in gaps[0]

        # List opportunities for project
        opps_resp = await client.get(f"/api/projects/{project_id}/opportunities", headers=headers)
        assert opps_resp.status_code == 200
        opps = opps_resp.json()
        assert len(opps) >= 1
        assert "feasibility_score" in opps[0]
