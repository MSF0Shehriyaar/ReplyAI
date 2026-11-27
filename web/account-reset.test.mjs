import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {resetAccounts} from './scripts/account-reset-core.mjs';
const {createClient}=createRequire(new URL('./instagram/package.json',import.meta.url))('@libsql/client');
async function fixture(){
 const db=createClient({url:'file::memory:'});
 await db.executeMultiple('CREATE TABLE workspace_state(key TEXT PRIMARY KEY,payload TEXT); CREATE TABLE encrypted_secrets(key TEXT PRIMARY KEY,cipher TEXT); CREATE TABLE threads(id TEXT); CREATE TABLE jobs(id TEXT); CREATE TABLE business_users(id TEXT); CREATE TABLE business_tenants(id TEXT)');
 for(const [key,value] of Object.entries({instagram_accounts:[{id:'one'},{id:'two'}],ai_providers:[{id:'provider-1',provider:'groq',verified:true}],primary_provider:'provider-1',provider_routing:{shared:true,approvedIds:['provider-1']},owner_credentials:{hasSignedUp:true},'owner_session:old':{user:'old'},settings:{profile:{name:'Old identity'},enabled:true},'snap:old':{private:'old media'}}))await db.execute({sql:'INSERT INTO workspace_state VALUES (?,?)',args:[key,JSON.stringify(value)]});
 for(const key of ['provider:provider-1','verify_token','instagram_app_secret','instagram:one','instagram-secret:two','google_drive_refresh_token'])await db.execute({sql:'INSERT INTO encrypted_secrets VALUES (?,?)',args:[key,'encrypted-'+key]});
 for(const table of ['threads','jobs','business_users','business_tenants'])await db.execute('INSERT INTO '+table+" VALUES ('old-record')");
 return db;
}
test('owner-requested reset removes accounts, private records and sessions while preserving exact provider credentials and routing',async()=>{
 const db=await fixture();let backup;
 try{
  const result=await resetAccounts(db,{settings:{enabled:true,profile:{name:''}},credentialBackup:async data=>{backup=data;}});
  assert.equal(result.removedInstagramAccounts,2);assert.equal(result.aiProvidersRetained,1);
  const secrets=(await db.execute('SELECT * FROM encrypted_secrets ORDER BY key')).rows;
  assert.deepEqual(secrets.map(r=>r.key),['instagram_app_secret','provider:provider-1','verify_token']);
  for(const row of secrets)assert.equal(row.cipher,'encrypted-'+row.key);
  assert.ok(backup.secrets.every(r=>!r.key.startsWith('instagram:')));
  const states=Object.fromEntries((await db.execute('SELECT * FROM workspace_state')).rows.map(r=>[r.key,JSON.parse(r.payload)]));
  assert.equal(states.owner_credentials,undefined);assert.equal(states['owner_session:old'],undefined);assert.equal(states['snap:old'],undefined);
  assert.equal(states.owner_setup_required,true);assert.equal(states.settings.enabled,false);assert.equal(states.settings.approval,true);assert.deepEqual(states.instagram_accounts,[]);
  assert.equal(states.primary_provider,'provider-1');assert.deepEqual(states.provider_routing.approvedIds,['provider-1']);
  for(const table of ['threads','jobs','business_users','business_tenants'])assert.equal((await db.execute('SELECT count(*) n FROM '+table)).rows[0].n,0);
 }finally{db.close();}
});
test('a failed credential backup rolls back without deleting any owner or account data',async()=>{
 const db=await fixture();
 try{
  await assert.rejects(resetAccounts(db,{settings:{},credentialBackup:async()=>{throw new Error('backup failed');}}),/backup failed/);
  assert.equal((await db.execute('SELECT count(*) n FROM encrypted_secrets')).rows[0].n,6);
  assert.equal((await db.execute("SELECT count(*) n FROM workspace_state WHERE key='owner_credentials'")).rows[0].n,1);
  assert.equal((await db.execute('SELECT count(*) n FROM threads')).rows[0].n,1);
 }finally{db.close();}
});
