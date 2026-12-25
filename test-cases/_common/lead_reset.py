"""The lead's leftovers taken off before a card starts, for every card of the generators that import this.

A lab character keeps what a run left: a full backpack (a quest reward or a loot then has no slot), or a death. `actions()` goes
first in every Setup (the generator's `finish()` adds it): a dead lead is revived, and every item in the bags is destroyed (worn
equipment, the bags themselves and the bank stay). A card gives itself what it needs afterwards, with `.additem`.

What one card alone depends on (a reputation, a quest, an event) is that card's own Setup."""

REVIVE = ("if UnitIsDeadOrGhost('player') then TargetUnit('player') SendChatMessage('.revive', 'SAY') return 'lead revived' end "
          "return 'lead alive'")
EMPTY_BAGS = ("ClearCursor() local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do if GetContainerItemLink(b, s) then "
              "PickupContainerItem(b, s) DeleteCursorItem() n = n + 1 end end end return 'lead bags emptied=' .. n .. ' end'")


def actions(lua, w):
    """The two actions, written with the generator's own `lua` and `w`."""
    return [lua(REVIVE, "FALLBACK, setup: a lead left dead by an earlier run is revived"), w(2),
            lua(EMPTY_BAGS, "FALLBACK, setup: what earlier runs left in the lead's bags is destroyed, so every reward and loot of this run fits"), w(1)]
