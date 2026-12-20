from datetime import date, timedelta
from decimal import Decimal
from app.db.session import engine, SessionLocal, Base
from app.models.entities import Customer, Technician, InstallationJob, ChecklistItem, ActivityLog

Base.metadata.create_all(bind=engine)
db=SessionLocal()
if db.query(Customer).count():
    print('Database already seeded'); db.close(); raise SystemExit
names=['Aarav Mehta','Priya Shah','Rohan Joshi','Ananya Iyer','Vikram Patil','Neha Kulkarni','Aditya Deshmukh','Kavya Sharma','Sanjay Gupta','Pooja Nair','Arjun Rao','Isha Bansal','Rahul Verma','Meera Kapoor','Nikhil Jain']
cities=['Nagpur','Pune','Surat','Mumbai','Ahmedabad','Pune','Nagpur','Surat','Mumbai','Ahmedabad','Pune','Nagpur','Mumbai','Ahmedabad','Surat']
states=['Maharashtra','Maharashtra','Gujarat','Maharashtra','Gujarat','Maharashtra','Maharashtra','Gujarat','Maharashtra','Gujarat','Maharashtra','Maharashtra','Maharashtra','Gujarat','Gujarat']
customers=[]
for i,name in enumerate(names):
    c=Customer(full_name=name,email=f'{name.lower().replace(" ",".")}@example.com',phone=f'+91 98765 {10010+i}',address=f'{101+i}, Green Residency, {cities[i]}',city=cities[i],state=states[i],notes='Fictional seed customer'); db.add(c); customers.append(c)
db.flush()
techs=[]
for i,(name,spec,status) in enumerate([('Suresh Patil','Rooftop Installation','Available'),('Farhan Sheikh','Electrical & Inverter','Busy'),('Amit Kumar','Commercial Solar','Available'),('Neha Reddy','Site Survey','Available'),('Vishal Shah','Grid Integration','On Leave'),('Rakesh Singh','Maintenance','Available')]):
    t=Technician(full_name=name,phone=f'+91 98765 {20010+i}',specialization=spec,availability_status=status); db.add(t); techs.append(t)
db.flush()
statuses=['Pending','Scheduled','In Progress','Completed','Completed','Cancelled','Scheduled','In Progress','Completed','Pending','Scheduled','Completed','In Progress','Pending','Scheduled','Completed','Cancelled','Completed','Scheduled','In Progress','Completed','Pending','Scheduled','Completed','In Progress']
priorities=['Low','Medium','High','Medium','Low','Medium','High','High','Medium','Low','Medium','High','Medium','High','Low','Medium','High','Low','Medium','High','Medium','Low','High','Medium','Medium']
base=date.today()-timedelta(days=20)
titles=['Residential rooftop system','Commercial solar array','Hybrid inverter upgrade','Housing society installation','Factory solar project','Home energy system','Warehouse rooftop setup','Office solar installation','Apartment terrace system','Carport solar project']
for i in range(25):
    c=customers[i%15]; capacity=Decimal(str([2,3,5,6,8,10,12,15,20][i%9]))
    j=InstallationJob(title=f'{titles[i%10]} — {c.city}',customer_id=c.id,technician_id=techs[i%6].id if i%5 else None,system_capacity_kw=capacity,installation_address=c.address,scheduled_date=base+timedelta(days=i*3),status=statuses[i],priority=priorities[i],estimated_cost=capacity*Decimal('61000'),notes='Seeded solar installation project'); db.add(j); db.flush()
    for title in ['Confirm site measurements','Verify electrical panel','Complete installation','Inspection and handover']:
        db.add(ChecklistItem(job_id=j.id,title=title,is_completed=(j.status=='Completed')))
for i in range(12): db.add(ActivityLog(entity_type='Job',entity_id=(i%25)+1,action=['Created','Updated','Status Changed','Scheduled'][i%4],description=['Created a new installation job','Updated project details','Changed installation status','Scheduled technician visit'][i%4]))
db.commit(); db.close(); print('Seeded 15 customers, 6 technicians, 25 jobs and checklist/activity data')
