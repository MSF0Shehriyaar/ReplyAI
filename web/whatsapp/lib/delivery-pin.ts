import type {DeliveryPin} from './model';

export function validCoordinates(lat:number,lng:number) {
  return Number.isFinite(lat)&&Number.isFinite(lng)&&Math.abs(lat)<=90&&Math.abs(lng)<=180;
}

export function pinDescription(pin:DeliveryPin) {
  if(pin.source==='manual') return 'Manually placed pin · accuracy not measured';
  if(!pin.accuracy) return 'Customer-supplied pin · accuracy unknown';
  const distance=pin.accuracy>=1000?(pin.accuracy/1000).toFixed(1)+' km':Math.ceil(pin.accuracy)+' m';
  return (pin.accuracy<=30?'Good location signal':pin.accuracy<=100?'Approximate location':'Broad location estimate')+' · within about '+distance;
}

type Result={pin?:DeliveryPin;reason:'accurate'|'timeout'|'permission'|'unavailable'};
type Callbacks={onUpdate:(pin:DeliveryPin)=>void;onFinish:(result:Result)=>void};

/** Keep the best fresh fix, never average different positions or manufacture accuracy. */
export function watchBestPosition(geolocation:Pick<Geolocation,'watchPosition'|'clearWatch'>,callbacks:Callbacks,options:{durationMs?:number;now?:()=>number}={}) {
  const now=options.now||Date.now,startedAt=now();
  let best:DeliveryPin|undefined,watchId:number|undefined,finished=false;
  const cleanup=()=>{clearTimeout(timer);if(watchId!==undefined)geolocation.clearWatch(watchId);};
  const finish=(reason:Result['reason'])=>{
    if(finished)return;
    finished=true;cleanup();callbacks.onFinish({pin:best,reason});
  };
  const timer=setTimeout(()=>finish('timeout'),options.durationMs??25000);
  try {
    watchId=geolocation.watchPosition(position=>{
      if(finished)return;
      const {latitude:lat,longitude:lng,accuracy}=position.coords,time=now();
      if(!validCoordinates(lat,lng)||!Number.isFinite(accuracy)||accuracy<=0||accuracy>100000||
        !Number.isFinite(position.timestamp)||position.timestamp<startedAt-1000||position.timestamp>time+1000||time-position.timestamp>10000)return;
      if(!best||accuracy<best.accuracy!) {
        best={lat,lng,accuracy,source:'device',capturedAt:position.timestamp,confirmed:false};
        callbacks.onUpdate(best);
      }
      if(accuracy<=25)finish('accurate');
    },error=>{
      // Transient timeouts/unavailable signals can recover before the overall deadline.
      if(error.code===1)finish('permission');
    },{enableHighAccuracy:true,timeout:10000,maximumAge:0});
    // Also handle implementations which call back synchronously.
    if(finished)geolocation.clearWatch(watchId);
  } catch { finish('unavailable'); }
  return ()=>{if(!finished){finished=true;cleanup();}};
}
