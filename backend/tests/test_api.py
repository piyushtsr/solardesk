from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.db.session import Base, get_db

engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
TestingSession=sessionmaker(bind=engine,autoflush=False)
Base.metadata.create_all(engine)
def override():
    db=TestingSession()
    try: yield db
    finally: db.close()
app.dependency_overrides[get_db]=override
client=TestClient(app)

def customer():
    return {'full_name':'Test Customer','email':'test@example.com','phone':'9876543210','address':'12 Solar Road','city':'Nagpur','state':'Maharashtra','notes':''}
def test_health(): assert client.get('/health').json()['status']=='ok'
def test_customer_crud_search_and_delete_constraint():
    r=client.post('/api/customers',json=customer()); assert r.status_code==201
    cid=r.json()['id']; assert client.get('/api/customers').json()['total']==1
    assert client.patch(f'/api/customers/{cid}',json={'city':'Pune'}).json()['city']=='Pune'
    tech=client.post('/api/technicians',json={'full_name':'Tester','phone':'9876500000','specialization':'Rooftop','availability_status':'Available'}).json()
    job=client.post('/api/jobs',json={'title':'Test Job','customer_id':cid,'technician_id':tech['id'],'system_capacity_kw':5,'installation_address':'12 Solar Road','scheduled_date':'2026-12-25','status':'Pending','priority':'High','estimated_cost':300000,'notes':''})
    assert job.status_code==201
    assert client.delete(f'/api/customers/{cid}').status_code==409
    jid=job.json()['id']; assert client.delete(f'/api/jobs/{jid}').status_code==200
    assert client.delete(f'/api/customers/{cid}').status_code==200

def test_technician_crud_and_constraint():
    r=client.post('/api/technicians',json={'full_name':'Tech Two','phone':'9876500011','specialization':'Grid','availability_status':'Available'}); assert r.status_code==201
    tid=r.json()['id']; assert client.patch(f'/api/technicians/{tid}',json={'availability_status':'Busy'}).json()['availability_status']=='Busy'
    assert client.get('/api/technicians?search=Tech').json()['total']>=1

def test_job_status_checklist_and_dashboard():
    c=client.post('/api/customers',json={**customer(),'email':'job@example.com'}).json()
    j=client.post('/api/jobs',json={'title':'Checklist Job','customer_id':c['id'],'system_capacity_kw':8,'installation_address':'Nagpur','scheduled_date':'2026-12-20','status':'Pending','priority':'Medium','estimated_cost':500000}).json(); jid=j['id']
    r=client.patch(f'/api/jobs/{jid}',json={'status':'Completed'}); assert r.json()['status']=='Completed'
    cl=client.post(f'/api/jobs/{jid}/checklist',json={'title':'Mount panels'}); assert cl.status_code==201
    cid=cl.json()['id']; assert client.patch(f'/api/checklist/{cid}',json={'is_completed':True}).json()['is_completed'] is True
    assert client.get('/api/dashboard/stats').json()['completed_installations']>=1
    assert client.delete(f'/api/checklist/{cid}').status_code==200

def test_validation():
    r=client.post('/api/customers',json={'full_name':'','email':'bad','phone':'1','address':'','city':'','state':''}); assert r.status_code==422
