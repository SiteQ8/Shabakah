---
id: 12
title: Chaining findings into access
tag: chaining
objective: Follow a trail from one small leak to real access, the way a real assessment runs.
est_min: 15
challenge_type: dynamic
challenge_check: console_hostname
challenge_prompt: Follow the trail to the cleartext console on port 2323, log in, and run HOSTNAME. What hostname does it report?
challenge_hint: The web login leaks a password in the clear, and robots.txt plus the admin notes point at a console on 2323 that reuses it. Log in with that user and password, then run HOSTNAME.
---

# Chaining findings into access

One finding rarely says much on its own. The value is in joining them: a small
leak leads to a document, the document to a credential, and the credential opens
a door. This lesson walks one full chain with only what the earlier lessons
taught you, and it passes several of the lab flags on the way.

## How an assessor thinks

After each finding, ask what it leads to. A cleartext password is a key, so look
for its lock. A hidden path tells you where the keys are kept. As long as there
is a trail, keep following it.

## Walk the chain

Start at the web service and read what it does not mean to show.

```
curl -s http://127.0.0.1:8080/robots.txt
```

robots.txt names paths that are meant to stay private, which is exactly why it
is worth reading. Follow them.

```
curl -s http://127.0.0.1:8080/admin-notes
curl -s http://127.0.0.1:8080/backup/config.bak
```

The notes mention a console that was never locked down, and the backup leaks
secrets that should never sit in a web root. Now recall lesson five, where the
legacy login sent a password in the clear.

```
curl -s http://127.0.0.1:8080/login
```

That same password is reused on the console on port 2323. Reuse is how one leak
becomes three. Connect and log in.

```
nc 127.0.0.1 2323
```

Once you are in, look around with the commands it offers.

```
HELP
HOSTNAME
USERS
LOGOUT
```

## Why a defender cares

Defenders often put off a finding because it seems minor, while attackers add
the minor ones together. A cleartext password, a forgotten backup and a reused
credential alarm nobody one at a time, and together they are full access. When
you triage findings, ask where each one leads.

## Try it

Follow the trail to the console on port 2323, log in with the credential you
found in the clear, and run HOSTNAME. Submit the hostname it prints. Along the
way you will pass several flags, so run `netsec ctf` to see the board.
