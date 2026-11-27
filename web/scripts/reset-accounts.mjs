import {createRequire} from 'node:module';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {randomBytes,createCipheriv,createDecipheriv} from 'node:crypto';
import {resetAccounts} from './account-reset-core.mjs';
import {defaults} from '../instagram/lib/model.ts';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../..');
process.loadEnvFile(resolve(root,'web/.env'));
const {createClient}=createRequire(new URL('../instagram/package.json',import.meta.url))('@libsql/client');
if(process.argv[2]!=='--apply-owner-requested-reset')throw new Error('Explicit reset flag required.');
if(!/^[a-f0-9]{64}$/i.test(process.env.CREDENTIALS_KEY||''))throw new Error('Credential encryption key is missing.');
const client=createClient({url:process.env.TURSO_DATABASE_URL,authToken:process.env.TURSO_AUTH_TOKEN});
try{
 const result=await resetAccounts(client,{settings:defaults,credentialBackup:async data=>{
  const directory=resolve(root,'outputs/private-backups');await mkdir(directory,{recursive:true});
  const file=resolve(directory,'preserved-api-keys-'+new Date().toISOString().replace(/[:.]/g,'-')+'.json.enc');
  const iv=randomBytes(12),key=Buffer.from(process.env.CREDENTIALS_KEY,'hex'),cipher=createCipheriv('aes-256-gcm',key,iv),aad=Buffer.from('ishvika-key-preservation-v1');cipher.setAAD(aad);
  const plain=JSON.stringify(data),encrypted=Buffer.concat([cipher.update(plain),cipher.final()]);
  await writeFile(file,JSON.stringify({iv:iv.toString('base64'),tag:cipher.getAuthTag().toString('base64'),data:encrypted.toString('base64')}),{flag:'wx',mode:0o600});
  const saved=JSON.parse(await readFile(file,'utf8')),decipher=createDecipheriv('aes-256-gcm',key,Buffer.from(saved.iv,'base64'));decipher.setAAD(aad);decipher.setAuthTag(Buffer.from(saved.tag,'base64'));
  if(Buffer.concat([decipher.update(Buffer.from(saved.data,'base64')),decipher.final()]).toString()!==plain)throw new Error('Private credential backup verification failed.');
 }});
 const receipt=resolve(root,'outputs/account-reset-receipt.json');await writeFile(receipt,JSON.stringify({at:new Date().toISOString(),...result},null,2),{mode:0o600});
 console.log(JSON.stringify(result,null,2));
}finally{client.close();}
