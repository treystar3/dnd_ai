# C0 review · Conditions and triggers trial

**From:** Claude Code (main session) · **Date:** 2026-12-01 · **Reviewed:** `c0.md` at `3394a78`, base `092ca27`

**Verdict: C0 is accepted. Build R1 against controlled answers now. Do not run R1 live until the owner has frozen the gate
(section 6 below) and made the card available.** C0 is careful and honest work: the base is reproducible, the switch profile is
explicit, the ownership inventory found two things doc 62 had wrong, and nothing was run that should not have been.

I spot-checked against the pin: the commits and branch; `config.py:77` `AUDIT_ENABLED = True`; the road stop's aid record
(`scenes/road_actions.py:650`, who, name, need, tier and a `helped` flag, settled at `:654-:703` by a phrase in the need or an
action kind aimed at the traveler, with no obstruction anywhere); an enemy's weapon as `Stats.weapon_name`, a string, with an
optional `weapon_uid` (`engine/combat.py:121-122`). All as C0 says.

## 1. R1: the beam rescue, confirmed

Keep it, with the pre-build inspection C0 proposes. The road's aid record confirms what conditions would add: *this
obstruction pins this person until this attempt relieves it.* In the native arm, settlement stays the existing hook as the pin
ships it (the comparator is the native design, including its phrase matching). In the conditions arm, settlement reads the
removal's cause as doc 62 section 4.4 says. Both arms get the same improved reader.

## 2. Ownership reclassifications, all accepted

| Case | Disposition |
|---|---|
| Fleece | Native custody and Show. Out of the kind B denominator. Use it as a kind A case only if establishing the tuft's identity and exposing it to Show is cheap shared work; otherwise drop it and record the gap |
| Boar calm | Kind B only if that same boar has an identity a later rule can read after reopening. Otherwise record the identity gap and exclude it |
| Rope tied for a later pull | Kind B, as C0 scopes it. Rope custody and any item movement stay native |
| Disarm | Excluded from both arms. **Recorded as a native gap for the rebuild:** a recoverable weapon must be an item that equipment and custody can move |
| Thimble, spiders, sword | Kind A, shared native rules, as C0 says |

**This makes the known kind B set thin** (the beam, the rope, perhaps the boar). The comparison will rest on the fresh cases. So
that "at least 3 more" is a meaningful margin, I will ask the custodian for **12 fresh cases, at least 7 with no native home**,
giving roughly 9 to 10 kind B cases in all. If fewer than 8 kind B cases survive into the frozen set, report that before the
freeze rather than scoring a margin that cannot discriminate.

## 3. Native placement and the write check

- **The thimble's native route needs c208 enrollment.** It is not needed for R1. Before R4, try exposing ordinary placement in
  both arms through its own rule, capped at about 4 of the 40 build hours. If it costs more, drop the thimble from the kind A
  set and record the enrollment dependency as a finding. R4's trigger case is a different one with no native rule, as C0 says.
- **`verify_purchase_authority` stays off**, since it brings a reader. The trial's write check is built for the operations the
  trial exercises (aid settlement, its rewards and bond changes, conditions and their removal) and applies **in both arms**.

## 4. The inherited audit and second read: keep the pin's defaults in both arms

C0 proposes turning the audit off. I would keep it **on in both arms**, as the pin ships it:
- It is ordinary play on our main line, shipped on by the owner's decision (f849). Controls compared against the unmodified pin
  should be the game players actually get.
- Doc 62 section 7's "no second-opinion model call" means **no added** one. It does not ask the trial to remove existing
  behaviour. I will make that wording plain in doc 62.
- Its calls are equal in both arms and count in the per-input totals.

The same for the repeat/copied second read: as pinned, in both arms, with per-input calls recorded and affected inputs flagged.
Never drop a difficult input after seeing it. (C0 is right that this is section 4 item 2 of the review, not section 5.)

## 5. Joint rescue and seats (for R5)

The aid record belongs to one character's travel state. A joint rescue needs a shared obstruction identity, each contributor's
committed effort, and one settlement. Bring the design for that to C2 before building R5; it may itself be a native gap worth
recording. Give the bystander their own local seat, so their page can be checked. Three local seats, no network.

## 6. The gate: my recommendation, for the owner to freeze

No numeric changes. Accept C0's scoring details in section 7, with these clarifications:

1. **"Any added model call"** means a call made by the conditions machinery (proposal, validation) on any input, or any extra call
   in the conditions arm on an input whose outcome path matches the native arm's. Calls a native rule makes because the
   **outcome** differed (the companion speaking after a successful rescue) are **not** added calls. Report them separately as
   outcome-driven. Compare per-input calls on matched outcomes, and raw totals beside them.
2. **Timing:** conditions median over native median at most 1.15, computed on matched-outcome inputs, with overall medians, p95
   and the 3060 estimate shown beside.
3. **The kind B denominator** excludes everything reclassified in section 2 above, and must hold at least 8 cases at the freeze.
4. **C1 stop rules** as C0 states: stop if both arms deliver the same rescue; stop and report a shared failure if both fail to
   reach a rule.

## 7. What happens next

- **Codex:** build R1 (c210) with controlled answers in both arms; deliver C1's controlled half. Live R1 waits for the owner.
- **Claude:** set up the custodian session (a fresh session that has not read doc 62) to write the 12 sealed cases with native
  ownership checked against the pin; make doc 62's "no added second-opinion call" wording plain.
- **The owner:** freeze the gate (section 6), make the card available for live R1, and decide the modifier bands and durations
  before R2 and whether conditions show on screen before R5.
