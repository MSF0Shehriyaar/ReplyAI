'use client';
import {useEffect,useId,useRef,useState} from 'react';
import {Check,MapPin,Navigation} from 'lucide-react';
import type {DeliveryPin} from '../../lib/model';
import {validCoordinates,watchBestPosition} from '../../lib/delivery-pin';
import DeliveryMap from './delivery-map';
import './delivery-pin.css';

type Props={value?:DeliveryPin;onChange:(pin?:DeliveryPin)=>void;enabled:boolean;active:boolean};
export default function DeliveryPinPicker({value,onChange,enabled,active}:Props) {
  const [locating,setLocating]=useState(false),[notice,setNotice]=useState(''),[mapOpen,setMapOpen]=useState(false);
  const [latitude,setLatitude]=useState(''),[longitude,setLongitude]=useState('');
  const cancel=useRef<(()=>void)|null>(null),id=useId();
  useEffect(()=>()=>cancel.current?.(),[]);
  useEffect(()=>{if(!active||!enabled){cancel.current?.();cancel.current=null;setLocating(false);}},[active,enabled]);

  function stop(){cancel.current?.();cancel.current=null;setLocating(false);}
  function select(pin?:DeliveryPin){stop();setNotice('');onChange(pin);}
  function locate(){
    stop();
    if(!window.isSecureContext){setNotice('This browser cannot find your place here. Use the map, or fill in your address.');return;}
    if(!navigator.geolocation){setNotice('We cannot find your place on this device. Use the map, or fill in your address.');return;}
    setLocating(true);setNotice('Please wait, up to 25 seconds. Stand near the door where you want the delivery.');
    cancel.current=watchBestPosition(navigator.geolocation,{
      onUpdate:pin=>onChange(pin),
      onFinish:({pin,reason})=>{
        setLocating(false);cancel.current=null;
        setNotice(reason==='permission'?'Your browser has blocked location access. Allow location and try again, or choose your place on the map.':
          pin?'Place found. Check the map, then tap “Yes, deliver here”.':
          'We could not find your place. Try near a window, choose it on the map, or just fill in your address.');
      },
    });
  }
  function useCoordinates(){
    const number=/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/;
    const lat=Number(latitude.trim()),lng=Number(longitude.trim());
    if(!number.test(latitude.trim())||!number.test(longitude.trim())||!validCoordinates(lat,lng)){
      setNotice('Enter a latitude from −90 to 90 and longitude from −180 to 180.');return;
    }
    select({lat,lng,source:'manual',capturedAt:Date.now(),confirmed:false});
  }
  return <section className="delivery-pin-picker" aria-labelledby={id+'-title'}>
    <header><MapPin size={20}/><div><h3 id={id+'-title'}>3. Show your place on the map</h3><p>You can skip this. Your written address is still needed.</p></div></header>
    <p>Are you at the delivery address now? Tap the button below. If you are somewhere else, choose the delivery place on the map.</p>
    <div className="delivery-pin-actions">
      <button type="button" disabled={!enabled||locating} onClick={locate}><Navigation size={16}/>{locating?'Finding your place…':value?'Find my place again':'Find where I am'}</button>
      {locating&&<button type="button" onClick={()=>{stop();setNotice('Search stopped. Check the place found, or skip the map.');}}>Stop</button>}
    </div>
    {notice&&<p role="status" aria-live="polite">{notice}</p>}
    {value&&<div className="delivery-pin-result" data-confirmed={value.confirmed===true}>
      <strong>{value.confirmed?'Place saved':'Is this the right place?'}</strong>
      <details className="delivery-pin-numbers"><summary>See how close the location is</summary><p>{value.source==='manual'?'You chose this spot on the map. The phone did not measure how close it is.':value.accuracy?'The place found may be about '+Math.ceil(value.accuracy)+' metres from where you are.':'We do not know how close this spot is.'}</p><p className="delivery-pin-coordinates">{value.lat.toFixed(6)}, {value.lng.toFixed(6)}</p></details>
      {value.source!=='manual'&&(value.accuracy??0)>100&&<p className="delivery-pin-warning">This place may be too far from your door. Move the map pin to your building, or skip the map.</p>}
      <p>{value.source==='manual'?'Check that the pin is on your building.':'Your phone may not find the exact spot. Check the pin before you say yes.'}</p>
      {value.confirmed?<p className="delivery-pin-confirmed"><Check size={16}/>You chose this place for delivery</p>:<button type="button" disabled={locating} onClick={()=>select({...value,confirmed:true})}>Yes, deliver here</button>}
      <button type="button" className="delivery-pin-remove" onClick={()=>select(undefined)}>Skip the map — use my address</button>
    </div>}
    {enabled&&<>
      <div className="delivery-map-consent"><p>OpenStreetMap shows the map. It can see the area you look at and your internet address (IP). We do not send it your name, phone or written address.</p><button type="button" aria-expanded={mapOpen} onClick={()=>setMapOpen(!mapOpen)}>{mapOpen?'Close map':'Choose my place on the map'}</button></div>
      {mapOpen&&active&&<DeliveryMap pin={value} onChange={pin=>select(pin)}/>}
      <details className="delivery-pin-manual"><summary>Use map numbers (only if you know them)</summary><p>Use the coordinates of the delivery entrance. Enter negative numbers for south or west.</p><div className="delivery-pin-inputs"><label htmlFor={id+'-lat'}>Latitude<input id={id+'-lat'} inputMode="decimal" autoComplete="off" placeholder="12.971600" value={latitude} onChange={e=>setLatitude(e.target.value)}/></label><label htmlFor={id+'-lng'}>Longitude<input id={id+'-lng'} inputMode="decimal" autoComplete="off" placeholder="77.594600" value={longitude} onChange={e=>setLongitude(e.target.value)}/></label></div><button type="button" onClick={useCoordinates}>Use these map numbers</button></details>
    </>}
  </section>;
}
