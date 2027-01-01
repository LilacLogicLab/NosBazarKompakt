# NosBasar Compact 1.8 EN

Extract the complete ZIP before running NosBasar-1.8-EN.exe. Keep _internal beside the executable. Your previous local journal is shared with version 1.4. Use only one version at a time for live receipt tracking.

## Bazaar filters

In the Bazaar, open Nostar’s Advanced Search → Shell. Tick the desired ranks for weapon or armour effects, set optional lower and upper limits and choose Confirm. Select Specialist and look up Golden Specialist Card Holder to filter Perfection. Expand SP points for the four individual ranges. Zero means no perfection bonus on an identified regular specialist card. Partner cards are excluded. For large searches the first scan may take several seconds. The local filter scans up to 500 result pages. Open individual listings first if only groups are shown.

## Archive

1. In Bazaar, select one server and search for a particular weapon or Golden Specialist Card Holder. Expand the desired result if only item groups appear. Wait for the individual listings to load.
2. Open Archive. Select Weapon / armour or Specialist to reveal the corresponding ranges. Read Bazaar imports the current result set, starting on the current page and continuing for up to 500 pages. Start on page 1 for full coverage.
3. Pick an effect such as Attack statistics (SP) increase or type Angriffsskillpunkte. Enter Min and/or Max and choose Apply. Use + Effect for several effects on the same listing. Reset clears all criteria.
4. For specialist cards, leave the weapon effect blank. Enter any combination of Attack, Defence, Element and HP/MP limits. Limits include both ends. Values in parentheses are excluded. Missing stats never satisfy a range.
5. Search both refreshes the Bazaar snapshot and reads Speaker. Select Live or a period of up to 14 calendar days including today. The date selection starts from your PC date. Nostar groups messages by Paris time. Read Speaker starts a new scan. Stop retains partial results.
6. Filter by server, text or source and select a row for details. Speaker statistics require linked cards. Text-only messages can be found by words. Search covers only messages Nostar displays. The scan stops after repeated unchanged batches or 30,000 messages in a day. Large scans can take a long time. No completeness guarantee.

## Price alerts

With 7% alerts enabled, the running app checks purchases by server and exact item name via the public Nostar website. This sends the item name and server to Nostar. Use English item names, particularly for purchases imported from German receipts. No price or quantity from the ledger is sent. Disable the checkbox to pause. One item is checked per minute at most, with at least five minutes between checks for the same item. Only individual offers with a known recent check time (up to 15 minutes) qualify. No direct Gameforge feed is used.

The app compares the lowest displayed first-page unit price after the configured percentage fee with your unit cost. A zero fee means gross return. A new qualifying observation at or above 7% triggers an in-app message and a Windows notification if supported. The same purchase must drop below the threshold before another alert in the same session. Enter a price from the game with Set daily price to check today's price manually. Check names, equipment variants, liquidity, sale and listing fees before trading. Listed prices do not guarantee a sale.


## 24h Movers

Select a server. The app reads every page of the unfiltered Bazaar catalog available through Nostar and checks the item IDs against the reported total. The progress count includes items ruled out because the latest price is stale, fewer than three units are listed, or the name is ambiguous. Expand Coverage & skipped items to see the breakdown.

For the remaining items, the app checks one price history at a time. A large server can take over an hour. Partial ranking means the scan is still incomplete. Stop pauses the scan and Resume continues it. Refresh catalog rebuilds the list. Check first moves an exact English name to the front of the queue. Progress is stored separately per server for up to 24 hours when local storage is available.

The ranking compares a reference price from the last 3 hours with the closest check 24 hours earlier, allowing a 3-hour difference. Both need at least 3 listings. Expired comparisons disappear. These are asking prices and may include different variants. No trade or purchase is made.

## Speaker · Advanced Search

Open Advanced Search to filter the item cards in the loaded messages. Choose weapon, armour or all shells, type an effect or select one from the suggestions and set an optional minimum rank and numeric range. Use + Effect to require multiple effects on the same item. Apply hides messages with no matching linked card. Clear restores the list. Values are inclusive and exclude bonuses in parentheses. A+ includes A and S. The Archive tab is separate.

### Windows inventory comparison

In 24h Movers select the character's server and start a scan. Open the Inventory tab. Green rows meet both targets. Icons load from the selected client when available. Initials stand in for missing icons. Journal mode uses historical purchased quantities, including items you may have sold. For a snapshot, start NosVibeBOT with Tool API v2 on this PC, click Connect NosVibe, approve game.read, select the character and click Read inventory. Choose All bags, Equipment, Main or Etc. Worn gear is excluded. Read again after changes. Disconnect clears the inventory. The authorization token is protected by Windows for the current user.

Green checks in the local table require both a 24h rise of at least 7% and at least 7% estimated return after the configured sale fee. Pending means no recent verified comparison. No cost means no matching journal entry on this server. Costs are quantity-weighted across matching purchases by name. Base item prices cannot distinguish upgrades or shells. Check variants and actual listings before selling.
