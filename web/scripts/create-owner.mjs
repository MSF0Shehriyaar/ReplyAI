import {createRequire} from 'node:module';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {randomBytes,pbkdf2Sync} from 'node:crypto';
import {createInterface} from 'node:readline/promises';
import {emitKeypressEvents} from 'node:readline';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../..');
process.loadEnvFile(resolve(root,'web/.env'));
if(!process.stdin.isTTY)throw new Error('Run this command in your private interactive terminal.');
const {createClient}=createRequire(new URL('../instagram/package.json',import.meta.url))('@libsql/client');
const client=createClient({url:process.env.TURSO_DATABASE_URL,authToken:process.env.TURSO_AUTH_TOKEN});
async function password(prompt){
 process.stdout.write(prompt);emitKeypressEvents(process.stdin);process.stdin.setRawMode(true);process.stdin.resume();
 return new Promise((resolve,reject)=>{
  let value='';const handler=(chunk,key)=>{
   if(key?.ctrl&&key.name==='c'){done();reject(new Error('Cancelled.'));}
   else if(key?.name==='return'){done();resolve(value);}
   else if(key?.name==='backspace')value=Array.from(value).slice(0,-1).join('');
   else if(chunk&&!key?.ctrl&&!/[\x00-\x1f\x7f]/.test(chunk))value+=chunk;
  };
  function done(){process.stdin.off('keypress',handler);process.stdin.setRawMode(false);process.stdin.pause();process.stdout.write('\n');}
  process.stdin.on('keypress',handler);
 });
}
try{
 if((await client.execute("SELECT key FROM workspace_state WHERE key='owner_credentials'")).rows.length)throw new Error('An owner already exists. This command cannot replace an existing owner.');
 const input=createInterface({input:process.stdin,output:process.stdout});
 const username=(await input.question('New owner username: ')).trim();input.close();
 if(!/^[\p{L}\p{N}_.@ -]{3,160}$/u.test(username))throw new Error('Use a username of 3-160 letters, numbers, spaces, dots, underscores or @.');
 const secret=await password('New password (hidden; at least 12 characters): ');
 if(secret!==secret.trim()||secret.length<12||secret.length>256)throw new Error('Use 12-256 characters with no leading or trailing spaces.');
 if(secret!==await password('Confirm password (hidden): '))throw new Error('Passwords did not match.');
 const salt=randomBytes(24).toString('hex');
 const credentials={username,salt,passwordHash:pbkdf2Sync(secret+salt,salt,100000,32,'sha256').toString('hex'),hasSignedUp:true,createdAt:Date.now()};
 const tx=await client.transaction('write');
 try{
  // No upsert: concurrent attempts must never overwrite the first owner.
  await tx.execute({sql:'INSERT INTO workspace_state(key,payload) VALUES (?,?)',args:['owner_credentials',JSON.stringify(credentials)]});
  await tx.execute("DELETE FROM workspace_state WHERE key='owner_setup_required' OR key LIKE 'owner_session:%' OR key LIKE 'owner_login_rate:%'");
  await tx.commit();console.log('Ishvika Automation owner created. Sign in using the new credentials.');
 }catch(error){await tx.rollback();throw error;}finally{tx.close();}
}finally{client.close();}
