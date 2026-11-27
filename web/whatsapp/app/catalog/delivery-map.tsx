'use client';
import {useEffect,useRef,useState} from 'react';
import type {DeliveryPin} from '../../lib/model';
import type {Map as LeafletMap,Marker,Circle} from 'leaflet';
import 'leaflet/dist/leaflet.css';

type Props={pin?:DeliveryPin;onChange:(pin:DeliveryPin)=>void};
export default function DeliveryMap({pin,onChange}:Props) {
  const container=useRef<HTMLDivElement>(null),currentPin=useRef(pin),change=useRef(onChange);
  const update=useRef<((pin?:DeliveryPin)=>void)|null>(null),placeCenter=useRef<(()=>void)|null>(null);
  const [ready,setReady]=useState(false),[zoom,setZoom]=useState(0),[error,setError]=useState('');
  useEffect(()=>{change.current=onChange;},[onChange]);
  useEffect(()=>{currentPin.current=pin;update.current?.(pin);},[pin]);
  useEffect(()=>{
    let cancelled=false,map:LeafletMap|undefined,marker:Marker|undefined,circle:Circle|undefined,observer:ResizeObserver|undefined;
    void import('leaflet').then(L=>{
      if(cancelled||!container.current)return;
      const point=currentPin.current;
      map=L.map(container.current,{scrollWheelZoom:false,zoomAnimation:false,fadeAnimation:false,markerZoomAnimation:false});
      map.setView(point?[point.lat,point.lng]:[20.5937,78.9629],point?17:4);
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
        maxZoom:19,referrerPolicy:'origin',
        attribution:'&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap contributors</a>',
      }).on('tileerror',()=>{if(!cancelled)setError('The map did not load. Close it and try again, or skip it and use your written address.');}).addTo(map);
      const select=(lat:number,lng:number)=>{
        if(!map||map.getZoom()<16){setError('Tap + to make the map bigger until you can see your street.');return;}
        setError('');change.current({lat,lng:((lng+180)%360+360)%360-180,source:'manual',capturedAt:Date.now(),confirmed:false});
      };
      map.on('click',event=>select(event.latlng.lat,event.latlng.lng));
      map.on('zoomend',()=>setZoom(map!.getZoom()));
      const render=(next?:DeliveryPin)=>{
        if(!map)return;
        if(circle){circle.remove();circle=undefined;}
        if(!next){marker?.remove();marker=undefined;return;}
        const position=L.latLng(next.lat,next.lng);
        if(!marker){
          marker=L.marker(position,{draggable:true,autoPan:true,title:'Delivery pin: drag to the building entrance',alt:'Delivery pin',
            icon:L.divIcon({className:'delivery-map-marker',html:'<span aria-hidden="true"></span>',iconSize:[32,40],iconAnchor:[16,40]})}).addTo(map);
          marker.on('dragend',()=>{
            const value=marker!.getLatLng();
            if(map!.getZoom()<16&&currentPin.current)marker!.setLatLng([currentPin.current.lat,currentPin.current.lng]);
            select(value.lat,value.lng);
          });
        }else marker.setLatLng(position);
        if(next.source!=='manual'&&next.accuracy){
          circle=L.circle(position,{radius:next.accuracy,color:'#456d59',fillOpacity:.12,weight:1,interactive:false}).addTo(map);
          map.fitBounds(circle.getBounds(),{maxZoom:18,padding:[24,24],animate:false});
        }else if(map.getZoom()<16||!map.getBounds().contains(position))map.setView(position,17,{animate:false});
      };
      update.current=render;render(point);
      placeCenter.current=()=>{const center=map!.getCenter();select(center.lat,center.lng);};
      observer=new ResizeObserver(()=>map?.invalidateSize({animate:false}));observer.observe(container.current);
      setZoom(map.getZoom());setReady(true);
    }).catch(()=>{if(!cancelled)setError('The map did not load. Try “Find where I am”, or use your written address.');});
    return()=>{cancelled=true;update.current=null;placeCenter.current=null;observer?.disconnect();map?.remove();};
  },[]);
  return <div className="delivery-map">
    <p>Tap + to see your street. Tap your building to put the pin there. You can drag the pin to your door.</p>
    <div className="delivery-map-canvas" ref={container} role="region" aria-label="Delivery location map. Use arrow keys to pan and plus or minus to zoom." tabIndex={0}/>
    {!ready&&!error&&<p role="status">Opening the map…</p>}
    {error&&<p className="delivery-pin-warning" role="alert">{error}</p>}
    <button type="button" disabled={!ready||zoom<16} onClick={()=>placeCenter.current?.()}>Put pin in the middle</button>
    {ready&&zoom<16&&<p>Tap + until you can see your street.</p>}
    <a className="delivery-map-issue" href="https://www.openstreetmap.org/fixthemap" target="_blank" rel="noopener noreferrer">Something wrong with the map?</a>
  </div>;
}
