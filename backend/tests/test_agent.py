from fastapi.testclient import TestClient
from app.main import app
from app.agent.schemas import ActionDecision, Observation

client = TestClient(app)

def test_action_schema_validation():
    a = ActionDecision(action='click', target_id='element_1', description='Open Customers')
    assert a.action.value == 'click'

def test_observation_schema_validation():
    o = Observation(route='/', title='Dashboard', viewport={'width':1280,'height':800})
    assert o.route == '/'

def test_agent_health_without_key():
    r = client.get('/api/agent/health')
    assert r.status_code == 200
    assert r.json()['status'] == 'ok'

def test_agent_websocket_session():
    with client.websocket_connect('/api/agent/session') as ws:
        session = ws.receive_json()
        assert session['type'] == 'session'
        ws.send_json({'type':'task','instruction':'complete the offline test','observation':{'route':'/','title':'Dashboard','page_text':'','viewport':{'width':1280,'height':800},'elements':[],'validation_errors':[],'loading':False}})
        ws.receive_json()  # activity
        decision = ws.receive_json()
        assert decision['type'] in ('status','action','error')
