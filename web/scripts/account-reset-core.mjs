import {createHash} from 'node:crypto';

export const RESET_TABLES=['catalog_checkouts','catalog_publications','outbound_deliveries','queue_leases','webhook_idempotency','whatsapp_number_owners','auto_rule_threads','auto_rule_daily','auth_sessions','tenant_connections','tenant_credentials','tenant_daily_usage','tenant_usage','tenant_settings','wa_orders','wa_jobs','wa_threads','wa_customers','wa_activity','wa_state','auth_rate_limits','business_users','business_tenants','jobs','threads','activity','usage'];
const configuration=new Set(['ai_providers','wa_providers','provider_routing','primary_provider','provider_route_active']);
const importantSecrets=new Set(['groq_key','gemini_key','openrouter_key','xai_key','cloudflare_key','horde_key','meta_secret','instagram_app_secret','verify_token']);
export const preserveSecret=key=>key.startsWith('provider:')||importantSecrets.has(key);
export function credentialFingerprint(rows){return createHash('sha256').update(JSON.stringify(rows.map(r=>({key:r.key,cipher:r.cipher})).sort((a,b)=>a.key.localeCompare(b.key)))).digest('hex');}

// All changes are made in one transaction. Credentials remain encrypted and
// their exact ciphertext is verified before the reset can commit.
export async function resetAccounts(client,{settings,credentialBackup,now=Date.now()}={}){
 if(typeof credentialBackup!=='function')throw new Error('A private encrypted-key backup is required.');
 const tx=await client.transaction('write');
 try{
  const tables=(await tx.execute("SELECT name FROM sqlite_master WHERE type='table'")).rows.map(r=>String(r.name));
  const states=(await tx.execute('SELECT key,payload FROM workspace_state')).rows;
  const secrets=(await tx.execute('SELECT key,cipher FROM encrypted_secrets')).rows;
  const retained=secrets.filter(r=>preserveSecret(r.key));
  const providers=states.filter(r=>configuration.has(r.key));
  const before=credentialFingerprint(retained);
  await credentialBackup({version:1,createdAt:now,secrets:retained,configuration:providers});
  const counts={};
  for(const table of RESET_TABLES)if(tables.includes(table)){
   counts[table]=Number((await tx.execute('SELECT count(*) n FROM '+table)).rows[0].n);
   await tx.execute('DELETE FROM '+table);
  }
  const accounts=JSON.parse(states.find(r=>r.key==='instagram_accounts')?.payload||'[]');
  await tx.execute('DELETE FROM workspace_state');
  for(const row of providers)await tx.execute({sql:'INSERT INTO workspace_state(key,payload) VALUES (?,?)',args:[row.key,row.payload]});
  for(const [key,value] of Object.entries({settings:{...settings,enabled:false,approval:true},instagram_accounts:[],connection:{},owner_setup_required:true})){
   await tx.execute({sql:'INSERT INTO workspace_state(key,payload) VALUES (?,?)',args:[key,JSON.stringify(value)]});
  }
  for(const row of secrets)if(!preserveSecret(row.key))await tx.execute({sql:'DELETE FROM encrypted_secrets WHERE key=?',args:[row.key]});
  const after=(await tx.execute('SELECT key,cipher FROM encrypted_secrets')).rows;
  if(credentialFingerprint(after)!==before)throw new Error('Credential preservation check failed.');
  for(const table of Object.keys(counts))if(Number((await tx.execute('SELECT count(*) n FROM '+table)).rows[0].n)!==0)throw new Error('Data reset verification failed.');
  await tx.commit();
  return {removedInstagramAccounts:accounts.length,removed:counts,apiSecretsRetained:retained.length,aiProvidersRetained:JSON.parse(providers.find(r=>r.key==='ai_providers')?.payload||'[]').length,removedAccountCredentials:secrets.length-retained.length,credentialFingerprint:before,ownerSetupRequired:true,automationEnabled:false};
 }catch(error){await tx.rollback();throw error;}finally{tx.close();}
}
