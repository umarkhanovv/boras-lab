import pytest
from httpx import AsyncClient

@pytest.mark.anyio
async def test_update_student_profile(async_client: AsyncClient):
    # Register a student
    await async_client.post("/auth/register", json={
        "email": "studentprofile@example.com",
        "password": "StrongPass123!",
        "role": "student",
        "name": "Student"
    })
    login = await async_client.post("/auth/login", json={"email": "studentprofile@example.com", "password": "StrongPass123!"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    # Update profile
    resp = await async_client.put("/profiles/me", json={"bio": "Hello"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json().get("bio") == "Hello"

@pytest.mark.anyio
async def test_add_skill_to_profile(async_client: AsyncClient):
    await async_client.post("/auth/register", json={"email": "skill@example.com","password": "StrongPass123!","role": "student","name": "Skill"})
    login = await async_client.post("/auth/login", json={"email": "skill@example.com", "password": "StrongPass123!"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    # Add skill
    resp = await async_client.post("/profiles/me/skills", json={"skill": "Python"}, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "Python" in data.get("skills", [])

@pytest.mark.anyio
async def test_add_more_than_20_skills_400(async_client: AsyncClient):
    await async_client.post("/auth/register", json={"email": "manyskills@example.com","password": "StrongPass123!","role": "student","name": "Many"})
    login = await async_client.post("/auth/login", json={"email": "manyskills@example.com", "password": "StrongPass123!"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    # Add 21 skills
    for i in range(21):
        await async_client.post("/profiles/me/skills", json={"skill": f"Skill{i}"}, headers=headers)
    # Attempt adding 22nd skill should fail
    resp = await async_client.post("/profiles/me/skills", json={"skill": "Skill22"}, headers=headers)
    assert resp.status_code == 400

@pytest.mark.anyio
async def test_cv_upload_pdf_success(async_client: AsyncClient, tmp_path):
    await async_client.post("/auth/register", json={"email": "cvpdf@example.com","password": "StrongPass123!","role": "student","name": "CV"})
    login = await async_client.post("/auth/login", json={"email": "cvpdf@example.com", "password": "StrongPass123!"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_bytes(b"%PDF-1.4 fake pdf content")
    files = {"file": ("sample.pdf", open(pdf_path, "rb"), "application/pdf")}
    resp = await async_client.post("/profiles/me/cv", files=files, headers=headers)
    assert resp.status_code == 200

@pytest.mark.anyio
async def test_cv_upload_non_pdf_rejected(async_client: AsyncClient, tmp_path):
    await async_client.post("/auth/register", json={"email": "cvtxt@example.com","password": "StrongPass123!","role": "student","name": "CVText"})
    login = await async_client.post("/auth/login", json={"email": "cvtxt@example.com", "password": "StrongPass123!"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    txt_path = tmp_path / "sample.txt"
    txt_path.write_text("Just a text file")
    files = {"file": ("sample.txt", open(txt_path, "rb"), "text/plain")}
    resp = await async_client.post("/profiles/me/cv", files=files, headers=headers)
    assert resp.status_code == 400

@pytest.mark.anyio
async def test_public_profile_increments_views(async_client: AsyncClient):
    # Register and login as student
    await async_client.post("/auth/register", json={"email": "publicview@example.com","password": "StrongPass123!","role": "student","name": "Public"})
    login = await async_client.post("/auth/login", json={"email": "publicview@example.com", "password": "StrongPass123!"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    # Make profile public
    await async_client.put("/profiles/me", json={"public": True}, headers=headers)
    # Get public profile (no auth)
    resp1 = await async_client.get(f"/profiles/public/{login.json()["id"]}")
    assert resp1.status_code == 200
    views1 = resp1.json().get("views")
    # Access again
    resp2 = await async_client.get(f"/profiles/public/{login.json()["id"]}")
    assert resp2.status_code == 200
    views2 = resp2.json().get("views")
    assert views2 == views1 + 1

@pytest.mark.anyio
async def test_owner_profile_update(async_client: AsyncClient):
    await async_client.post("/auth/register", json={"email": "ownerupd@example.com","password": "StrongPass123!","role": "owner","name": "OwnerU"})
    login = await async_client.post("/auth/login", json={"email": "ownerupd@example.com", "password": "StrongPass123!"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    # Update owner profile
    resp = await async_client.put("/profiles/me", json={"company": "NewCo"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json().get("company") == "NewCo"
