from datetime import date
from decimal import Decimal
from io import StringIO
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import StreamingResponse
from sqlalchemy import func, or_, extract
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.entities import Customer as CustomerModel, Technician as TechnicianModel, InstallationJob as JobModel, ChecklistItem as ChecklistModel, ActivityLog
from app.schemas.entities import Customer, CustomerCreate, CustomerUpdate, Technician, TechnicianCreate, TechnicianUpdate, Job, JobCreate, JobUpdate, Checklist, ChecklistCreate, ChecklistUpdate, Activity

router = APIRouter()

def paginate(query, db: Session, page: int, page_size: int):
    total = query.order_by(None).count()
    items = query.offset((page-1)*page_size).limit(page_size).all()
    return {"items": items, "total": total, "page": page, "page_size": page_size, "pages": max(1, (total+page_size-1)//page_size)}

def log(db: Session, type_: str, id_: int, action: str, description: str):
    db.add(ActivityLog(entity_type=type_, entity_id=id_, action=action, description=description))

def validate_enum(field, value, allowed):
    if value is not None and value not in allowed:
        raise HTTPException(422, detail=f"Invalid {field}: {value}")

@router.get("/customers")
def customers(search: str="", city: str="", page: int=Query(1,ge=1), page_size: int=Query(10,ge=1,le=100), db: Session=Depends(get_db)):
    q=db.query(CustomerModel)
    if search:
        like=f"%{search}%"; q=q.filter(or_(CustomerModel.full_name.ilike(like),CustomerModel.email.ilike(like),CustomerModel.phone.ilike(like)))
    if city: q=q.filter(CustomerModel.city==city)
    q=q.order_by(CustomerModel.full_name)
    result=paginate(q,db,page,page_size); result["items"]=[Customer.model_validate(x).model_dump() for x in result["items"]]; return result

@router.get("/customers/{id}", response_model=Customer)
def get_customer(id: int, db: Session=Depends(get_db)):
    x=db.get(CustomerModel,id)
    if not x: raise HTTPException(404,"Customer not found")
    return x

@router.post("/customers", response_model=Customer, status_code=201)
def create_customer(data: CustomerCreate, db: Session=Depends(get_db)):
    x=CustomerModel(**data.model_dump()); db.add(x); db.flush(); log(db,"Customer",x.id,"Created",f"Created customer {x.full_name}"); db.commit(); db.refresh(x); return {"id":x.id,"full_name":x.full_name,"email":x.email,"phone":x.phone,"address":x.address,"city":x.city,"state":x.state,"notes":x.notes,"created_at":x.created_at,"updated_at":x.updated_at}

@router.patch("/customers/{id}", response_model=Customer)
def update_customer(id: int, data: CustomerUpdate, db: Session=Depends(get_db)):
    x=db.get(CustomerModel,id)
    if not x: raise HTTPException(404,"Customer not found")
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(x,k,v)
    log(db,"Customer",id,"Updated",f"Updated customer {x.full_name}"); db.commit(); db.refresh(x); return {"id":x.id,"full_name":x.full_name,"email":x.email,"phone":x.phone,"address":x.address,"city":x.city,"state":x.state,"notes":x.notes,"created_at":x.created_at,"updated_at":x.updated_at}

@router.delete("/customers/{id}")
def delete_customer(id: int, db: Session=Depends(get_db)):
    x=db.get(CustomerModel,id)
    if not x: raise HTTPException(404,"Customer not found")
    if x.jobs: raise HTTPException(409,"Cannot delete customer because existing installation jobs are linked to this customer")
    db.delete(x); log(db,"Customer",id,"Deleted",f"Deleted customer {x.full_name}"); db.commit(); return {"detail":"Customer deleted"}

@router.get("/technicians")
def technicians(search: str="", availability: str="", page: int=Query(1,ge=1), page_size: int=Query(10,ge=1,le=100), db: Session=Depends(get_db)):
    q=db.query(TechnicianModel)
    if search:
        like=f"%{search}%"; q=q.filter(or_(TechnicianModel.full_name.ilike(like),TechnicianModel.specialization.ilike(like),TechnicianModel.phone.ilike(like)))
    if availability: q=q.filter(TechnicianModel.availability_status==availability)
    q=q.order_by(TechnicianModel.full_name)
    result=paginate(q,db,page,page_size); result["items"]=[Technician.model_validate(x).model_dump() for x in result["items"]]; return result

@router.get("/technicians/{id}", response_model=Technician)
def get_technician(id: int, db: Session=Depends(get_db)):
    x=db.get(TechnicianModel,id)
    if not x: raise HTTPException(404,"Technician not found")
    return x

@router.post("/technicians", response_model=Technician, status_code=201)
def create_technician(data: TechnicianCreate, db: Session=Depends(get_db)):
    validate_enum("availability_status",data.availability_status,["Available","Busy","On Leave"])
    x=TechnicianModel(**data.model_dump()); db.add(x); db.flush(); log(db,"Technician",x.id,"Created",f"Created technician {x.full_name}"); db.commit(); db.refresh(x); return {"id":x.id,"full_name":x.full_name,"phone":x.phone,"specialization":x.specialization,"availability_status":x.availability_status,"created_at":x.created_at,"updated_at":x.updated_at}

@router.patch("/technicians/{id}", response_model=Technician)
def update_technician(id: int, data: TechnicianUpdate, db: Session=Depends(get_db)):
    x=db.get(TechnicianModel,id)
    if not x: raise HTTPException(404,"Technician not found")
    validate_enum("availability_status",data.availability_status,["Available","Busy","On Leave"])
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(x,k,v)
    log(db,"Technician",id,"Updated",f"Updated technician {x.full_name}"); db.commit(); db.refresh(x); return {"id":x.id,"full_name":x.full_name,"phone":x.phone,"specialization":x.specialization,"availability_status":x.availability_status,"created_at":x.created_at,"updated_at":x.updated_at}

@router.delete("/technicians/{id}")
def delete_technician(id: int, db: Session=Depends(get_db)):
    x=db.get(TechnicianModel,id)
    if not x: raise HTTPException(404,"Technician not found")
    if x.jobs: raise HTTPException(409,"Cannot delete technician because existing installation jobs are assigned to this technician")
    db.delete(x); log(db,"Technician",id,"Deleted",f"Deleted technician {x.full_name}"); db.commit(); return {"detail":"Technician deleted"}

@router.get("/jobs")
def jobs(search: str="", status: str="", priority: str="", technician_id: int|None=None, date_from: date|None=None, date_to: date|None=None, sort: str="scheduled_date", page: int=Query(1,ge=1), page_size: int=Query(10,ge=1,le=100), db: Session=Depends(get_db)):
    q=db.query(JobModel)
    if search:
        like=f"%{search}%"; q=q.join(Customer).filter(or_(InstallationJob.title.ilike(like),CustomerModel.full_name.ilike(like)))
    if status: q=q.filter(JobModel.status==status)
    if priority: q=q.filter(InstallationJob.priority==priority)
    if technician_id: q=q.filter(InstallationJob.technician_id==technician_id)
    if date_from: q=q.filter(JobModel.scheduled_date>=date_from)
    if date_to: q=q.filter(JobModel.scheduled_date<=date_to)
    if sort=="-scheduled_date": q=q.order_by(JobModel.scheduled_date.desc())
    elif sort=="title": q=q.order_by(InstallationJob.title)
    elif sort=="-title": q=q.order_by(InstallationJob.title.desc())
    else: q=q.order_by(JobModel.scheduled_date)
    result=paginate(q,db,page,page_size); result["items"]=[Job.model_validate(x).model_dump() for x in result["items"]]; return result

@router.get("/jobs/{id}", response_model=Job)
def get_job(id: int, db: Session=Depends(get_db)):
    x=db.get(JobModel,id)
    if not x: raise HTTPException(404,"Job not found")
    return x

def validate_job(db,data):
    if not db.get(CustomerModel,data.customer_id): raise HTTPException(422,"Customer not found")
    if data.technician_id is not None and not db.get(TechnicianModel,data.technician_id): raise HTTPException(422,"Technician not found")
    validate_enum("status",getattr(data,"status",None),["Pending","Scheduled","In Progress","Completed","Cancelled"])
    validate_enum("priority",getattr(data,"priority",None),["Low","Medium","High"])

@router.post("/jobs", response_model=Job, status_code=201)
def create_job(data: JobCreate, db: Session=Depends(get_db)):
    validate_job(db,data); x=JobModel(**data.model_dump()); db.add(x); db.flush(); log(db,"Job",x.id,"Created",f"Created installation job {x.title}"); db.commit(); db.refresh(x); return {"id":x.id,"title":x.title,"customer_id":x.customer_id,"technician_id":x.technician_id,"system_capacity_kw":x.system_capacity_kw,"installation_address":x.installation_address,"scheduled_date":x.scheduled_date,"status":x.status,"priority":x.priority,"estimated_cost":x.estimated_cost,"notes":x.notes,"created_at":x.created_at,"updated_at":x.updated_at}

@router.patch("/jobs/{id}", response_model=Job)
def update_job(id: int, data: JobUpdate, db: Session=Depends(get_db)):
    x=db.get(JobModel,id)
    if not x: raise HTTPException(404,"Job not found")
    cid=data.customer_id if data.customer_id is not None else x.customer_id
    tid=data.technician_id if data.technician_id is not None else x.technician_id
    if not db.get(CustomerModel,cid): raise HTTPException(422,"Customer not found")
    if tid is not None and not db.get(TechnicianModel,tid): raise HTTPException(422,"Technician not found")
    validate_enum("status",data.status,["Pending","Scheduled","In Progress","Completed","Cancelled"]); validate_enum("priority",data.priority,["Low","Medium","High"])
    old_status=x.status
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(x,k,v)
    action="Status Changed" if data.status and data.status!=old_status else "Updated"
    desc=f"Changed job status from {old_status} to {x.status}" if action=="Status Changed" else f"Updated installation job {x.title}"
    log(db,"Job",id,action,desc); db.commit(); db.refresh(x); return {"id":x.id,"title":x.title,"customer_id":x.customer_id,"technician_id":x.technician_id,"system_capacity_kw":x.system_capacity_kw,"installation_address":x.installation_address,"scheduled_date":x.scheduled_date,"status":x.status,"priority":x.priority,"estimated_cost":x.estimated_cost,"notes":x.notes,"created_at":x.created_at,"updated_at":x.updated_at}

@router.delete("/jobs/{id}")
def delete_job(id: int, db: Session=Depends(get_db)):
    x=db.get(JobModel,id)
    if not x: raise HTTPException(404,"Job not found")
    title=x.title; db.delete(x); log(db,"Job",id,"Deleted",f"Deleted installation job {title}"); db.commit(); return {"detail":"Job deleted"}

@router.get("/jobs/{id}/checklist", response_model=list[Checklist])
def list_checklist(id: int, db: Session=Depends(get_db)):
    if not db.get(JobModel,id): raise HTTPException(404,"Job not found")
    return db.query(ChecklistModel).filter(ChecklistModel.job_id==id).order_by(ChecklistItem.id).all()

@router.post("/jobs/{id}/checklist", response_model=Checklist, status_code=201)
def add_checklist(id: int, data: ChecklistCreate, db: Session=Depends(get_db)):
    if not db.get(JobModel,id): raise HTTPException(404,"Job not found")
    x=ChecklistModel(job_id=id,title=data.title); db.add(x); db.flush(); log(db,"Checklist",x.id,"Created",f"Added checklist item {x.title}"); db.commit(); db.refresh(x); return {"id":x.id,"job_id":x.job_id,"title":x.title,"is_completed":x.is_completed,"created_at":x.created_at,"updated_at":x.updated_at}

@router.patch("/checklist/{id}", response_model=Checklist)
def update_checklist(id: int, data: ChecklistUpdate, db: Session=Depends(get_db)):
    x=db.get(ChecklistModel,id)
    if not x: raise HTTPException(404,"Checklist item not found")
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(x,k,v)
    log(db,"Checklist",id,"Updated",f"Updated checklist item {x.title}"); db.commit(); db.refresh(x); return {"id":x.id,"job_id":x.job_id,"title":x.title,"is_completed":x.is_completed,"created_at":x.created_at,"updated_at":x.updated_at}

@router.delete("/checklist/{id}")
def delete_checklist(id: int, db: Session=Depends(get_db)):
    x=db.get(ChecklistModel,id)
    if not x: raise HTTPException(404,"Checklist item not found")
    title=x.title; db.delete(x); log(db,"Checklist",id,"Deleted",f"Deleted checklist item {title}"); db.commit(); return {"detail":"Checklist item deleted"}

@router.get("/dashboard/stats")
def dashboard(db: Session=Depends(get_db)):
    statuses={s:db.query(JobModel).filter(JobModel.status==s).count() for s in ["Pending","Scheduled","In Progress","Completed","Cancelled"]}
    return {"total_customers":db.query(CustomerModel).count(),"total_jobs":db.query(JobModel).count(),"pending_jobs":statuses["Pending"],"active_installations":statuses["In Progress"],"completed_installations":statuses["Completed"],"total_capacity_kw":float(db.query(func.coalesce(func.sum(JobModel.system_capacity_kw),0)).scalar()),"job_status_distribution":statuses,"recent_activity":db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(8).all(),"upcoming_installations":db.query(JobModel).filter(JobModel.status.in_(["Pending","Scheduled"])).order_by(JobModel.scheduled_date).limit(5).all()}

@router.get("/activity", response_model=list[Activity])
def activity(limit: int=Query(50,ge=1,le=200), db: Session=Depends(get_db)):
    return db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(limit).all()

@router.get("/reports/summary")
def report_summary(date_from: date|None=None, date_to: date|None=None, db: Session=Depends(get_db)):
    q=db.query(JobModel)
    if date_from: q=q.filter(JobModel.scheduled_date>=date_from)
    if date_to: q=q.filter(JobModel.scheduled_date<=date_to)
    jobs=q.all(); statuses={s:sum(j.status==s for j in jobs) for s in ["Pending","Scheduled","In Progress","Completed","Cancelled"]}
    cities={}
    for j in jobs:
        c=j.customer.city; cities[c]=cities.get(c,0)+1
    return {"total_installations":len(jobs),"completed_installations":statuses["Completed"],"pending_installations":statuses["Pending"],"total_capacity_kw":float(sum((j.system_capacity_kw for j in jobs),Decimal(0))),"estimated_revenue":float(sum((j.estimated_cost for j in jobs),Decimal(0))),"job_status_distribution":statuses,"installations_by_city":cities}

@router.get("/reports/export")
def report_export(date_from: date|None=None, date_to: date|None=None, db: Session=Depends(get_db)):
    q=db.query(JobModel)
    if date_from: q=q.filter(JobModel.scheduled_date>=date_from)
    if date_to: q=q.filter(JobModel.scheduled_date<=date_to)
    output=StringIO(); output.write("ID,Title,Customer,City,Status,Priority,Capacity kW,Scheduled Date,Estimated Cost INR\n")
    for j in q.order_by(JobModel.scheduled_date).all():
        output.write(f'{j.id},"{j.title}","{j.customer.full_name}","{j.customer.city}",{j.status},{j.priority},{j.system_capacity_kw},{j.scheduled_date},{j.estimated_cost}\n')
    return StreamingResponse(iter([output.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=solardesk-report.csv"})
