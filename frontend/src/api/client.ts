import axios from 'axios'
const apiOrigin=import.meta.env.VITE_API_BASE_URL?.replace(/\/$/,'')||''
export const api=axios.create({baseURL:`${apiOrigin}/api`})
export interface Page<T>{items:T[];total:number;page:number;page_size:number;pages:number}
export interface Customer{id:number;full_name:string;email:string;phone:string;address:string;city:string;state:string;notes?:string}
export interface Technician{id:number;full_name:string;phone:string;specialization:string;availability_status:string}
export interface Job{id:number;title:string;customer_id:number;technician_id?:number|null;system_capacity_kw:number;installation_address:string;scheduled_date:string;status:string;priority:string;estimated_cost:number;notes?:string}
export interface Checklist{id:number;job_id:number;title:string;is_completed:boolean}
export const customers={list:(params:any)=>api.get<Page<Customer>>('/customers',{params}).then(r=>r.data),get:(id:number)=>api.get<Customer>(`/customers/${id}`).then(r=>r.data),create:(data:any)=>api.post<Customer>('/customers',data).then(r=>r.data),update:(id:number,data:any)=>api.patch<Customer>(`/customers/${id}`,data).then(r=>r.data),remove:(id:number)=>api.delete(`/customers/${id}`)}
export const technicians={list:(params:any)=>api.get<Page<Technician>>('/technicians',{params}).then(r=>r.data),get:(id:number)=>api.get<Technician>(`/technicians/${id}`).then(r=>r.data),create:(data:any)=>api.post<Technician>('/technicians',data).then(r=>r.data),update:(id:number,data:any)=>api.patch<Technician>(`/technicians/${id}`,data).then(r=>r.data),remove:(id:number)=>api.delete(`/technicians/${id}`)}
export const jobs={list:(params:any)=>api.get<Page<Job>>('/jobs',{params}).then(r=>r.data),get:(id:number)=>api.get<Job>(`/jobs/${id}`).then(r=>r.data),create:(data:any)=>api.post<Job>('/jobs',data).then(r=>r.data),update:(id:number,data:any)=>api.patch<Job>(`/jobs/${id}`,data).then(r=>r.data),remove:(id:number)=>api.delete(`/jobs/${id}`),checklist:(id:number)=>api.get<Checklist[]>(`/jobs/${id}/checklist`).then(r=>r.data),addChecklist:(id:number,title:string)=>api.post<Checklist>(`/jobs/${id}/checklist`,{title}).then(r=>r.data),updateChecklist:(id:number,data:any)=>api.patch<Checklist>(`/checklist/${id}`,data).then(r=>r.data),removeChecklist:(id:number)=>api.delete(`/checklist/${id}`)}
export const dashboard=()=>api.get('/dashboard/stats').then(r=>r.data)
export const reports=(params:any)=>api.get('/reports/summary',{params}).then(r=>r.data)
export const activity=()=>api.get('/activity').then(r=>r.data)
