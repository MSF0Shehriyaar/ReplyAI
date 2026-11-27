import {test} from 'node:test';
import assert from 'node:assert/strict';
import {watchBestPosition,pinDescription,validCoordinates} from './whatsapp/lib/delivery-pin.ts';
import {deliveryAddressSchema,deliveryLocationFromAddress} from './whatsapp/lib/checkout-contract.ts';

const address={fullName:'Fixture customer',phone:'919876543210',line1:'Flat 4, Building A',line2:'Sample Road',locality:'Sample locality',city:'Bengaluru',state:'Karnataka',pincode:'560001',country:'India',type:'home'};
function harness(t){
  t.mock.timers.enable({apis:['setTimeout','Date'],now:100000});
  const updates=[],finished=[],cleared=[];let success,failure,options;
  const geo={watchPosition(ok,fail,opts){success=ok;failure=fail;options=opts;return 7;},clearWatch(id){cleared.push(id);}};
  const stop=watchBestPosition(geo,{onUpdate:p=>updates.push(p),onFinish:r=>finished.push(r)});
  return {updates,finished,cleared,stop,options,error:code=>failure({code}),fix:(accuracy,lat=12,lng=77,timestamp=Date.now())=>success({coords:{accuracy,latitude:lat,longitude:lng},timestamp})};
}
test('location improves until accurate and stops without accepting late callbacks',t=>{
  const h=harness(t);assert.deepEqual(h.options,{enableHighAccuracy:true,timeout:10000,maximumAge:0});
  h.fix(500);h.fix(60);h.fix(200);h.fix(18);
  assert.deepEqual(h.updates.map(p=>p.accuracy),[500,60,18]);assert.equal(h.finished[0].reason,'accurate');assert.deepEqual(h.cleared,[7]);
  h.fix(1);t.mock.timers.tick(26000);assert.equal(h.finished.length,1);assert.equal(h.updates.length,3);
});
test('deadline retains the best fix, without claiming coarse readings are precise',t=>{
  const h=harness(t);h.fix(1200);h.error(2);h.error(3);h.fix(3000);t.mock.timers.tick(25000);
  assert.equal(h.finished[0].pin.accuracy,1200);assert.equal(h.finished[0].reason,'timeout');assert.deepEqual(h.cleared,[7]);
  assert.match(pinDescription(h.finished[0].pin),/Broad.*1.2 km/);
});
test('stale, impossible, future and invalid readings are ignored, while zero coordinates work',t=>{
  const h=harness(t);h.fix(5,12,77,1);h.fix(5,12,77,110000);h.fix(NaN);h.fix(0);h.fix(-1);h.fix(10,91);h.fix(10,12,181);
  assert.equal(h.updates.length,0);h.fix(20,0,-77);assert.equal(h.finished[0].pin.lat,0);assert.equal(h.finished[0].pin.lng,-77);
});
test('denied permission ends the search and cancel never saves a late location',t=>{
  const denied=harness(t);denied.error(1);assert.equal(denied.finished[0].reason,'permission');assert.deepEqual(denied.cleared,[7]);
  denied.fix(10);assert.equal(denied.updates.length,0);
});
test('closing or changing a pin stops tracking without firing a completion callback',t=>{
  const h=harness(t);h.fix(50);h.stop();h.stop();h.fix(10);h.error(1);t.mock.timers.tick(25000);
  assert.deepEqual(h.cleared,[7]);assert.equal(h.finished.length,0);assert.equal(h.updates.length,1);
});
test('unavailable geolocation fails cleanly and leaves no timer',t=>{
  t.mock.timers.enable({apis:['setTimeout']});const finished=[];
  watchBestPosition({watchPosition(){throw Error('unavailable');},clearWatch(){}},{onUpdate(){assert.fail();},onFinish:r=>finished.push(r)});
  t.mock.timers.tick(25000);assert.equal(finished.length,1);assert.equal(finished[0].reason,'unavailable');
});
test('checkout validates manual and device pins and preserves legacy measured pins',()=>{
  const valid=coordinates=>deliveryAddressSchema.safeParse({...address,coordinates}).success;
  assert.equal(deliveryAddressSchema.safeParse({...address,line1:'4',line2:'MG Rd'}).success,true);
  assert.equal(deliveryAddressSchema.safeParse({...address,line1:' ',line2:'MG Rd'}).success,false);
  assert.equal(valid(undefined),true);assert.equal(valid({lat:0,lng:-77,accuracy:40}),true);
  assert.equal(valid({lat:12,lng:77,source:'manual',confirmed:true}),true);
  assert.equal(valid({lat:12,lng:77,source:'manual',confirmed:true,accuracy:1}),false);
  assert.equal(valid({lat:12,lng:77,source:'device',confirmed:true}),false);
  assert.equal(valid({lat:12,lng:77,source:'device',confirmed:true,accuracy:25}),true);
  for(const point of [{lat:12,lng:77,source:'manual'},{lat:91,lng:77,accuracy:1},{lat:12,lng:Infinity,accuracy:1},{lat:12,lng:77,accuracy:1,confirmed:false},{lat:12,lng:77,accuracy:1,verified:true}])assert.equal(valid(point),false);
});
test('saved directions use the exact point, retain source and accuracy, and never verify the postal address',()=>{
  for(const coordinates of [{lat:0,lng:-77.3,source:'device',accuracy:23,capturedAt:100000,confirmed:true},{lat:12.971612,lng:77.594623,source:'manual',confirmed:true}]){
    const loc=deliveryLocationFromAddress({...address,coordinates},100000);
    assert.deepEqual(loc.structuredAddress.coordinates,coordinates);assert.equal(loc.verified,false);assert.equal(loc.needsReview,true);
    assert.equal(new URL(loc.directionsUrl).searchParams.get('destination'),`${coordinates.lat},${coordinates.lng}`);
    assert.equal(new URL(loc.mapUrl).searchParams.get('query'),`${coordinates.lat},${coordinates.lng}`);
  }
  assert.match(pinDescription({lat:12,lng:77,source:'manual'}),/accuracy not measured/);
  assert.equal(validCoordinates(NaN,0),false);
});
