# Ishvika Automation owner setup

The configured application database was reset at the owner's request. Both
Instagram connections, their saved access tokens, conversations, jobs, media
records, usage, business records, owner credentials and sessions were removed.
Five AI provider connections and their encrypted keys were retained, along with
the shared Meta application secrets and webhook verification token. The existing
database, encryption and session-signing environment keys must remain configured.

Create the replacement owner from your own private terminal at the repository
root:

```powershell
node web/scripts/create-owner.mjs
```

Enter the new username and a password of at least 12 characters when prompted.
Password input is hidden. The command refuses to replace an existing owner and
does not print the password. Public owner registration remains disabled.

Then sign in, fill in the new profile, add the new Instagram connection, and test
the retained provider keys. Automation remains paused until configured.

The repository branding is now Ishvika Automation. Deploy the updated web code
and rebuild the admin Expo application to update their installed/live interfaces.
Existing URLs, mobile package identifiers and cookie names were retained for
compatibility; changing the display name does not rename hosting domains.

The reset receipt is in the ignored outputs directory. A verified encrypted copy
of preserved API credentials is in outputs/private-backups; no historical message
or customer database was copied for this reset. Keep web/.env and those encrypted
credentials private. The standalone watch demo and its model files were outside
the connected-account database reset.
