# Winterspring, round 1: the reds and their causes

Round 1 ran every card once per mode on 2026-11-14: C++ on w2, rows on w1. ws-rivern and ws-mauari were green and are not listed. The generator changes below regenerate them too, because they share the Setup.

## ws-lorax

**C++ (w2-20261114-175452) and rows (w1-20261114-181822): Setup could not be judged and the run stopped at line 89.**

- **Cause:** the world proof's one `.go creature 42301` came from map 0 (the run starts in Stormwind or Stratholme). It landed on Artorius's spawn row (7909.7, -4598.7, 710), but he was elsewhere on his loop. His spawn has flag 1 (active), so he is always loaded and walks his 156-point loop. `.go creature` follows a creature's live spot only when the player is on the same map (`Commands.cpp` `.go creature`: `GetMap()->GetCreature`, otherwise the spawn row).
  - Deciding log lines: `by-name: "Artorius" (AnyUnit) -> NO MATCH over 43 named candidates` in runner-trt.log, then `wait_for: no 'AIName: ' in the chat log within 20 s (step Setup, line 89)`.
- **Class:** card.
- **Fix:** the world proof now hops twice (`hop_art`). The first hop lands on map 1 and the second follows his live spot. The proof that this works: in w2-20261114-175941 the second `.go creature 42301` of ws-artorius, made on map 1, landed at his live spot 7701.8, -4471.6. ws-rivern and ws-mauari had the same latent fault and were green only because Artorius happened to be near (or the run started on map 1). They get the same fix.

## ws-artorius

**Rows (w1-20261114-182534): Setup could not be judged and the run stopped at line 112.**

- **Cause:** the same as ws-lorax. Deciding line: `by-name: "Artorius" (AnyUnit) -> NO MATCH over 39 named candidates`.
- **Class:** card.
- **Fix:** the direct Setup now hops twice (`hop_art`).

**C++ (w2-20261114-175941), Setup: the premise was unmet.**

- **Cause:** the single hop from map 0 landed on the spawn row. Deciding lua line: `if sp off d=230.3 dz=68.1`.
- **Class:** card.
- **Fix:** two hops. The Setup then reads Artorius's `.gps` and the player's `.gps` back to back (he walks about 2.5 yd/s). Only after that does it re-pick him for the AI read and the name read; before, those reads sat between the two `.gps` reads.

**C++ (w2-20261114-175941), Without: could not be judged and the run stopped at line 173.**

- **Cause:** the re-hop was followed by 12 s of waits: the hop's own 8 s, `.gm off` / `.gm visible on`, and 2 s more. By then Artorius had walked on. The pick found him at 31.1 yd, and 2.5 s of following was not enough. Deciding lines: `click on 0xf1300038c300a53d -> OutOfRange`, then `out of range: .go creature 42301 first (step Without, line 173)`.
- **Class:** card.
- **Fix:** Without and Hello now do `.gm off` before the hop and wait 1.5 s after it. The player then follows him until `CheckInteractDistance('target', 3)` holds (at most 15 s), plus 1.5 s, and only then clicks. A click needs 5.56 yd.

The steps from Unmask on were never reached. They are not judged in this round.

## ws-yeti

**C++ (w2-20261114-175727) and rows (w1-20261114-182319): Chase is red.**

- **Cause:** Legacki's 17163 never hits the yeti on either world. It hits Witch Doctor Mau'ari:
  - `2026-11-14 17:59:15.688 spell 17163 by 10978 hit on 10307` (w2);
  - `18:25:08.236 spell 17163 by 10978 hit on 10307` (w1).

  Meanwhile the yeti 10980 was about 4.5 yd from Legacki, and the step saw 0 `gone 10980`. The reason: 17163 is a positive dummy with an area target (implicit A 22 / B 7). No `spell_script_target` row names 10980, so the core fills the area with the caster's friends (`Spell.cpp:2523`). Mau'ari shares Legacki's faction 855; the player's guardian does not.
- **Class:** module / base data, equal on both modes. The red is the same on both worlds, and both the rows package and the C++ rely on the hit. It is not the card.
- **Cheapest fix:** a world row `spell_script_target (17163, 1, 10980)` through a wip update. It applies to both worlds.
- **Card:** unchanged. The clause stays, because it proves UY3. SHEET UY3 and D13 now record this finding.

## Ready for round 2

- ws-lorax and ws-artorius: ready, run on both modes.
- ws-yeti: Chase stays red on both modes until the 17163 row lands. Its other steps are green.
- ws-rivern and ws-mauari: changed only in the Setup (one hop more). Rerun them alongside.
- **Order:** do not run ws-artorius at the same time as another Winterspring card on the same world. The other cards prove the world on Artorius and need him as the Amiable on his loop, not mid-transform. His Clean step respawns him, so a card that follows on that world is fine.
