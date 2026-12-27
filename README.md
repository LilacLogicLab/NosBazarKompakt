# NosBazarKompakt

[![Download NosBazarKompakt for Windows](https://img.shields.io/badge/Download_for_Windows-v1.4.0_%C2%B7_ZIP-8957e5?style=for-the-badge)](https://github.com/LilacLogicLab/NosBazarKompakt/releases/download/v1.4.0/NosBazarKompakt.zip?download=1)

**[Download the Windows app](https://github.com/LilacLogicLab/NosBazarKompakt/releases/download/v1.4.0/NosBazarKompakt.zip?download=1)** · [Release notes](https://github.com/LilacLogicLab/NosBazarKompakt/releases/tag/v1.4.0) · [Python entry point](kompakt.py)

Search the NosTale Bazaar in multiple languages, inspect linked items in Speaker messages and track prices and purchases on your PC. The interface is in English.

## Run on Windows

1. Download **NosBazarKompakt.zip** above. GitHub’s green Code menu downloads the source files.
2. Extract the entire ZIP. Keep the **_internal** folder next to **NosBasar-1.4-EN.exe**.
3. Run **NosBasar-1.4-EN.exe**. Bazaar and Speaker require internet access and depend on Nostar.

## Compare prices

Choose one server in **Bazaar**, search for an item and open **Market & Purchases → Capture prices**. This saves the lowest visible unit price per item name from listings up to 60 minutes old. Variants with the same name are grouped. A new observation replaces that day’s value.

The chart covers up to 90 days of saved or imported prices. With a price today and at least seven earlier observation days, the app highlights prices at least 15% above or below the prior median. These are asking prices. Actual sales and fees can change the result.

![Market chart with simulated prices](market.png)

## Track purchases

Enter the server, item, date, unit price and quantity, then select **Record purchase**. Click a purchase to open its chart. **Prepare sale** copies a price or message for you to use in the game. The app does not place orders.

![Purchase ledger with simulated transactions](purchases.png)

Both screenshots use sample data.

**Privacy:** Prices and purchases are stored locally in `%LOCALAPPDATA%\NosBasar\preise.sqlite`. Optional **Live receipts** scans the primary screen locally every 0.7 seconds while enabled. It recognizes German “Kauf abgeschlossen” receipts at the tested UI scale. Select the correct server first, show only one Bazaar and check the recorded values. Use **Load receipt** to review a screenshot before saving.

## Run from source

Tested with Python 3.13 on Windows. From the repository directory in PowerShell, run the following commands.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe kompakt.py
```

To build the Windows distribution, run `.\.venv\Scripts\python.exe -m PyInstaller NosBasar-1.4-EN.spec`. The output is in `dist\NosBasar-1.4-EN`.

## 💜 Credits

- **Market & Speaker Data:** [Nostar.fr – Gstar Bazar](https://www.nostar.fr/en/bazar)
- **Development:** LilacLogicLab
- **Vibe-coded with ChatGPT** ✨

*This is an unofficial fan-made project and is not affiliated with Gameforge, NosTale or Nostar.*
