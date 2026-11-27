'use client';
import {useId} from 'react';
import type {DeliveryAddress} from '../../lib/model';

type Props={address:DeliveryAddress;onChange:(key:keyof DeliveryAddress,value:string)=>void};
type Field={key:keyof DeliveryAddress;label:string;example:string;auto:string;hint?:string;optional?:boolean};
const contact:Field[]=[
  {key:'fullName',label:'Your name',example:'Name of the person getting the order',auto:'name'},
  {key:'phone',label:'Your WhatsApp number',example:'10-digit mobile number',auto:'tel',hint:'Use this same number to send your order on WhatsApp.'},
];
const place:Field[]=[
  {key:'line1',label:'House number and building',example:'House 12, 2nd floor, Rose Apartments',auto:'address-line1'},
  {key:'line2',label:'Street or road name',example:'School Road',auto:'address-line2'},
  {key:'locality',label:'Area name',example:'Gandhi Nagar',auto:'address-level3'},
  {key:'pincode',label:'6-digit PIN code',example:'For example: 560001',auto:'postal-code',hint:'The PIN code used by your post office.'},
  {key:'city',label:'City or town',example:'For example: Bengaluru',auto:'address-level2'},
  {key:'state',label:'State',example:'For example: Karnataka',auto:'address-level1'},
];
const extra:Field[]=[
  {key:'landmark',label:'A well-known place nearby',example:'Near the bus stop or opposite the school',auto:'off',optional:true},
  {key:'alternatePhone',label:'Another phone number',example:'Only if you want to add one',auto:'tel',optional:true},
];

export default function DeliveryAddressFields({address,onChange}:Props) {
  const id=useId();
  function field({key,label,example,auto,hint,optional}:Field){
    const phone=key==='phone'||key==='alternatePhone',pin=key==='pincode';
    return <label key={key} htmlFor={id+'-'+key}>
      <span>{label}</span>
      <input id={id+'-'+key} required={!optional} type={phone?'tel':'text'} inputMode={pin?'numeric':phone?'tel':'text'} autoComplete={auto}
        placeholder={example} minLength={key==='line1'?1:key==='line2'||key==='fullName'||key==='locality'||key==='city'||key==='state'?2:undefined}
        pattern={pin?'[1-9][0-9]{5}':phone?'\\+?[0-9\\s\\(\\)\\-]{8,31}':undefined}
        maxLength={pin?6:phone?32:key==='fullName'||key==='locality'||key==='landmark'?120:key==='city'||key==='state'?100:180}
        value={String(address[key]||'')} onChange={event=>{event.target.setCustomValidity('');onChange(key,event.target.value);}} onInvalid={event=>{event.currentTarget.closest('details')?.setAttribute('open','');event.currentTarget.setCustomValidity(pin?'Enter your 6-digit PIN code.':phone?'Enter a working phone number.':'Please fill in '+label.toLowerCase()+'.');}} aria-describedby={hint?id+'-'+key+'-help':undefined}/>
      {hint&&<small id={id+'-'+key+'-help'}>{hint}</small>}
    </label>;
  }
  return <>
    <fieldset className="delivery-address-group"><legend><span>1</span>Your name and phone</legend><div className="delivery-address-fields">{contact.map(field)}</div></fieldset>
    <fieldset className="delivery-address-group"><legend><span>2</span>Your address</legend><p>Where should we bring your order? Fill in each box below.</p><div className="delivery-address-fields">{place.map(field)}</div><p className="delivery-address-country">Delivery in India</p></fieldset>
    <details className="delivery-address-extra"><summary>Add more details (you can skip this)</summary><div className="delivery-address-fields">{extra.map(field)}<label><span>Anything the delivery person should know?</span><textarea rows={2} maxLength={500} placeholder="For example: call me when you reach the gate" value={address.instructions||''} onChange={event=>onChange('instructions',event.target.value)}/></label><label><span>Is this your home or work?</span><select value={address.type} onChange={event=>onChange('type',event.target.value)}><option value="home">Home</option><option value="work">Work</option><option value="other">Another place</option></select></label></div></details>
  </>;
}
