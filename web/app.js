const map=new maplibregl.Map({container:"map",style:"https://tiles.openfreemap.org/styles/dark",center:[108.2,25.9],zoom:7.2,pitch:0});
map.addControl(new maplibregl.NavigationControl({showCompass:false}),"bottom-right");
const data={type:"FeatureCollection",features:[
{type:"Feature",properties:{name:"肇兴侗寨",note:"示例地点 · 非导航坐标"},geometry:{type:"Point",coordinates:[108.17,25.93]}},
{type:"Feature",properties:{name:"堂安梯田",note:"示例地点 · 非导航坐标"},geometry:{type:"Point",coordinates:[108.19,25.91]}},
{type:"Feature",properties:{name:"加榜梯田",note:"示例地点 · 非导航坐标"},geometry:{type:"Point",coordinates:[108.55,25.72]}}
]};
map.on("load",()=>{map.addSource("atlas-places",{type:"geojson",data,cluster:true,clusterRadius:40});
map.addLayer({id:"clusters",type:"circle",source:"atlas-places",filter:["has","point_count"],paint:{"circle-color":"#d9c8a4","circle-radius":["step",["get","point_count"],14,10,19,30,24],"circle-stroke-color":"#17211f","circle-stroke-width":2}});
map.addLayer({id:"cluster-count",type:"symbol",source:"atlas-places",filter:["has","point_count"],layout:{"text-field":["get","point_count_abbreviated"],"text-size":11},paint:{"text-color":"#17211f"}});
map.addLayer({id:"place-dots",type:"circle",source:"atlas-places",filter:["!",["has","point_count"]],paint:{"circle-radius":6,"circle-color":"#eee7d8","circle-stroke-color":"#17211f","circle-stroke-width":2}});
});
map.on("click","place-dots",e=>{const p=e.features[0].properties,c=e.features[0].geometry.coordinates;const safe=s=>String(s).replace(/[&<>"]/g,"");new maplibregl.Popup().setLngLat(c).setHTML("<strong>"+safe(p.name)+"</strong><p>"+safe(p.note)+"</p>").addTo(map);});
map.on("mouseenter","place-dots",()=>map.getCanvas().style.cursor="pointer");map.on("mouseleave","place-dots",()=>map.getCanvas().style.cursor="");
document.getElementById("upload").addEventListener("click",async()=>{const token=document.getElementById("token").value,files=[...document.getElementById("files").files],status=document.getElementById("status"),button=document.getElementById("upload");if(!token||!files.length){status.textContent="请填写 Token 并选择文件。";return;}button.disabled=true;try{for(let i=0;i<files.length;i++){const form=new FormData();form.append("file",files[i]);const res=await fetch("http://localhost:8000/api/media",{method:"POST",headers:{Authorization:"Bearer "+token},body:form});if(!res.ok)throw new Error("上传失败："+files[i].name+" ("+res.status+")");status.textContent="已处理 "+(i+1)+" / "+files.length;}status.textContent="导入完成。后续版本将增加媒体地图和导入任务管理。";}catch(e){status.textContent=e.message;}finally{button.disabled=false;}});
