# Company photos in every stock video of Bahrain AI Stocks

Daniel's rule (13-dic-2026, permanent, all stock videos of the channel): **when a video talks about a company, it shows a photo of
that company.** Only Wikimedia Commons files with a free licence (CC0, public domain, CC BY, CC BY-SA), with author and licence on
screen. If there is no free photo that clearly shows the company (plant, headquarters, branch, products, port...), the scene goes out
without a photo. Never press, stock-agency or company-website pictures.

## Where it is used
- `../dividends/` (weekly dividends Short): `foto` key on hook, pay and list rows.
- `../calendar/` (weekly results calendar): company slides show the photo of their ticker automatically (`"foto": ""` = none).
- `../daily-bahrain/make-video-bahrain.py`: news scene; `"foto": "<TICKER>"` in video-bahrain.json for the company the day is about
  (default: the day's biggest mover with a photo in the library). `make-short-bahrain.py`: `"foto"` on a `cifra` scene about one company.
- `../educativo/`: cover of the lesson and title of its Short show the lesson's stock (`VJ["ticker"]`; `"foto": ""` = none).
- Results videos (make-video-bahrain.py in the project files): add the photo of the company with `photos_bahrain.paste`.

## Library
`photos-bahrain.json`: `{"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo": "File:…", "autor", "licencia", "pagina", "y" (0-1 vertical
framing), "nombre" (Arabic name), "que" (what it shows)}}`. Code: `photos_bahrain.py` (photo, credit, paste, data_uri).

## Adding a company (Wikimedia is blocked from the Claude container: search and download run in GitHub Actions)
The Chile channel's tool is reused as is (`fotos-cl/pedir.sh` + `fotos-chile.yml`, which only keep free licences and ≥900 px):
1. `bash fotos-cl/pedir.sh buscar bh-<id> <request.json> <scratch>/c` with `{"buscar": {"NBB": ["National Bank of Bahrain"]}}`:
   leaves `candidatos.json` and thumbnails. Look at them and pick one that clearly shows the company. Ask for 6 companies at most per
   request: Wikimedia answers 429 to bigger ones.
2. `bash fotos-cl/pedir.sh bajar bh-<id> <request.json> <scratch>/b` with `{"bajar": {"NBB": "File:Name.jpg"}}`: leaves `NBB.jpg` (1280 px) and `creditos.json`.
3. Copy the jpg to `img/<ticker>.jpg` (lower case), add the entry with the data of `creditos.json`, commit it with the video.

Status 13-dic-2026: searched all ~34 Bahraini listings; only a few have a clear free photo on Commons (see the json). The rest go out without photo.
