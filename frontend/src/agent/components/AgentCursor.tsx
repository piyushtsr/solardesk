import { useEffect } from 'react'

export function AgentCursor(){
 useEffect(()=>{const cursor=document.createElement('div');cursor.className='agent-cursor';cursor.innerHTML='<span></span>';document.body.appendChild(cursor);const move=(el:Element)=>{const r=el.getBoundingClientRect();cursor.style.opacity='1';cursor.style.transform=`translate(${r.left+r.width/2}px,${r.top+r.height/2}px)`};const observer=new MutationObserver(()=>{const el=document.querySelector('.agent-element-highlight');if(el)move(el);else cursor.style.opacity='0'});observer.observe(document.body,{attributes:true,subtree:true,attributeFilter:['class']});return()=>{observer.disconnect();cursor.remove()}},[])
 return null
}
