# IVX-SEC-VPN v0.1: a unit joins the fleet's VPN from the ground station, on the cable

Status: proposal, 28 December 2026 (revisor). It asks nothing of the security model that the model does not already say:
P4, P8, P11, N1–N3 and B4 of Perotheia's Security-Model, and N-1/N-2 of IVX-SEC v0.2.

## 1. The owner's words

"we need procedure how to join the rig into the tail scale from ground station. Is it possible without breaking
security? … if we limit it to cable only, which is the obvious. We can do the tail scale enrollment from ground
station. There was in the older version something about this, but after new security design you have to check it
again."

## 2. What the older version did, and why it does not carry over

The ground station mints a joining key (`api/gs_api/vpn.py`): single use, pre-authorised, tagged, one hour, one day
at most. The key fits P4 as it is. It reached a theia rig as a colony deployment secret: colony's SSH into the rig, a
0600 file, removed after the join. That road is not open to a car: the station's shell key is in the manufacturing
image alone (P2), and the owner ruled out a trigger program on the car ("extending the attack surface"). The car
already has one door the station speaks to: com, with mutual TLS and a role per call (N3).

## 3. The procedure

The owner's part, once per fleet:
- the tailnet's policy: the tag `tag:fleet-car`, owned by the station's API token. Rules: the station reaches a car on
  7700, 7710 and 7711; the owner's own machines reach 22; nothing else comes in; a car reaches the station only (N2);
- the station's API token, in the 0600 file that `TS_API_TOKEN_FILE` names on nuc, allowed to make keys for
  `tag:fleet-car` only. Today the setting is there but the file is not, so the station mints nothing.

For each unit, a person with the role operator, at the station's page:
1. The unit is in the register, active, on the cable, parked, and not on the tailnet yet. The page shows "Join the fleet VPN".
2. The station mints one key for this unit: single use, pre-authorised, `tag:fleet-car`, one hour, its description the
   unit id (P4). The key is in no log, tag, record or URL (B4).
3. The station hands it to the unit's com over the cable, on mutual TLS, with its own certificate (role `gs`):
   `FleetView.JoinVpn{key}`.
4. On the unit, com hands it to the provisioning program, the root part that the model names for enrolment (SEC-WP12).
   That program alone passes it to the VPN client: `tailscale up --auth-key=file:<0600 file in /run>`, with the
   hostname the unit id, the tag, no SSH of the VPN's own, no routes taken, and no exit node. It removes the file in
   the same step. It refuses, with the reason, when:
   - the unit is already a member;
   - the car is not parked;
   - the call did not come in on the cable's interface: a second limit, never the proof (principle 3).
5. The unit answers with its tailnet address. The station records it as `remote_ip`, and from then on reaches the unit
   there first. A key not used within its hour is revoked (`vpn.revoke_key`).

Leaving: retiring a unit removes its VPN membership (P11). A unit is never joined twice; a new board is a new unit (P9).

## 4. Against the model

| rule | how it holds |
|---|---|
| P4 | one unit, one use, one hour; the key never rests on the unit |
| N1 | the VPN is access only: com on it is the same mutual TLS and roles as on the cable |
| N2 | a car reaches the station and no other car, by the tailnet's rule and the car's own firewall |
| N-1 | the VPN client is the public zone's one listener; com does not bind to the public zone |
| N-2 | the VPN's own traffic leaves on the public zone, nothing else of the fleet's |
| B4 | the key is in no log, trace or record, on either side |
| the `vpn` key | made by the VPN client when the unit joins, and never leaves the unit. The joining key is not it. |
| I5 | no key is shared: one key per unit |

What it does not change: a stranger in the tailnet (T9) reaches closed doors, since every door needs a fleet certificate.

## 5. Who builds what

- The base: tailscaled, started and not joined, its state in `/var/lib/tailscale` on the system partition (it is the
  unit's identity, not data). Nothing else in the base: the rest comes by the bundle, since theia and tailscale are on
  the updater's closed list.
- Theia: `FleetView.JoinVpn` in com, and the provisioning program's join step, with tests (revisor).
- The ground station: the page's button, the route, the mint with `tag:fleet-car` for the class car, and `remote_ip`
  recorded from the answer (revisor).
- The tailnet's policy and the token: the owner.
