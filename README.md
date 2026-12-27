# NosBazarKompakt

[![Download NosBazarKompakt for Windows](https://img.shields.io/badge/Download_for_Windows-v1.6.0_%C2%B7_ZIP-8957e5?style=for-the-badge)](https://github.com/LilacLogicLab/NosBazarKompakt/releases/download/v1.6.0/NosBazarKompakt-1.6-EN.zip?download=1)

**[Download the Windows app](https://github.com/LilacLogicLab/NosBazarKompakt/releases/download/v1.6.0/NosBazarKompakt-1.6-EN.zip?download=1)** · [Release notes](https://github.com/LilacLogicLab/NosBazarKompakt/releases/tag/v1.6.0) · [Python entry point](kompakt.py)

Search the NosTale Bazaar in multiple languages, inspect linked items in Speaker messages and track prices and purchases on your PC. The interface is in English.

## Run on Windows

1. Download **NosBazarKompakt-1.6-EN.zip** above. GitHub’s green Code menu downloads the source files.
2. Extract the entire ZIP. Keep the **_internal** folder next to **NosBasar-1.6-EN.exe**.
3. Run **NosBasar-1.6-EN.exe**. Bazaar and Speaker require internet access and depend on Nostar.

## Find the right equipment

Select **Weapon** or **Armour** in the Bazaar, search for your item and choose an effect. Enter a minimum, a maximum or both. **+ Effect** requires another effect on the same listing. Select **Apply** to filter the loaded results.

For specialist cards, select **Specialist** and search for **Golden Specialist Card Holder**. Set a **Perfection** range, then expand **SP points** to filter attack, defence, element and HP/MP separately. Partner cards are excluded.

![Weapon effect filter in the Bazaar with seller names hidden](filters.png)

## Search Speaker and Bazaar together

Open **Archive** and select **Search both** to compare the current Bazaar search with live Speaker messages or up to 14 calendar days of archived messages. Stat filters require linked item details. Text search also works on plain messages. Results depend on what Nostar captured and may be incomplete. See the [usage guide](GUIDE.md) for search limits.

## Get a 7% price alert

With **7% alerts** enabled, the running app checks purchased items by server and exact English name. Automatic checks use offers checked within the last 15 minutes. A potential return of at least 7% after the configured percentage fee triggers an in-app alert and a Windows notification where supported. The default fee is zero. Check upgrades and other variants before trading.

**Data sharing** — Alerts are enabled by default. The app searches Nostar using the item name and server. Purchase costs and quantities stay local. Uncheck **7% alerts** to pause these requests. Nostar data may be delayed.

## Compare prices

Choose one server in **Bazaar**, search for an item and open **Market & Purchases → Capture prices**. This saves the lowest visible unit price per item name from listings up to 60 minutes old. Variants with the same name are grouped. A new observation replaces that day’s value.

The chart covers up to 90 days of saved or imported prices. With a price today and at least seven earlier observation days, the app highlights prices at least 15% above or below the prior median. These are asking prices. Actual sales and fees can change the result.

![Market chart with simulated prices](market.png)

## Track purchases

Enter the server, item, date, unit price and quantity, then select **Record purchase**. Click a purchase to open its chart. **Prepare sale** copies a price or message for you to use in the game. The app does not place orders.

![Purchase ledger with simulated transactions](purchases.png)

The chart and purchase ledger screenshots use sample data from version 1.4.

**Privacy:** Prices and purchases are stored locally in `%LOCALAPPDATA%\NosBasar\preise.sqlite`. Optional **Live receipts** scans the primary screen locally every 0.7 seconds while enabled. It recognizes German “Kauf abgeschlossen” receipts at the tested UI scale. Select the correct server first, show only one Bazaar and check the recorded values. Use **Load receipt** to review a screenshot before saving.

## Run from source

Tested with Python 3.13 on Windows. From the repository directory in PowerShell, run the following commands.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe kompakt.py
```

To build the Windows distribution, run `.\.venv\Scripts\python.exe -m PyInstaller NosBasar-1.6-EN.spec`. The output is in `dist\NosBasar-1.6-EN`.

## 💜 Credits

- **Market & Speaker Data:** [Nostar.fr – Gstar Bazar](https://www.nostar.fr/en/bazar)
- **Development:** LilacLogicLab
- **Vibe-coded with ChatGPT** ✨

*This is an unofficial fan-made project and is not affiliated with Gameforge, NosTale or Nostar.*
