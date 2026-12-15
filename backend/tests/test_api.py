import io
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_health():
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'


def test_ai_fallback_or_model_status():
    response = client.get('/api/ai/status')
    assert response.status_code == 200
    assert 'status' in response.json()


def test_prediction_rejects_invalid_upload():
    response = client.post('/api/ai/predict', files={'file': ('note.txt', io.BytesIO(b'hello'), 'text/plain')})
    assert response.status_code == 415


def test_create_and_list_assessment():
    response = client.post('/api/assessments', data={'category':'Laptop','condition':'Good','weight_kg':'2.1','operational_status':'Working'})
    assert response.status_code == 201, response.text
    item = response.json()
    assert item['category'] == 'Laptop'
    assert client.get('/api/assessments').status_code == 200


def test_csv_export():
    response = client.get('/api/export/csv')
    assert response.status_code == 200
    assert 'item_id' in response.text


def test_pdf_generation():
    item = client.get('/api/assessments').json()[0]
    response = client.get(f"/api/reports/{item['id']}/pdf")
    assert response.status_code in (200, 503)
    if response.status_code == 200:
        assert response.content.startswith(b'%PDF')
