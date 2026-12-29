from pathlib import Path
import re

path = Path('sabry_download.py')
s = path.read_text(encoding='utf-8')
if 'APP_NAME = "Sabry Download 3.3.34"' in s:
    print('Manhuako ya está aplicado.')
    raise SystemExit(0)
if 'APP_NAME = "Sabry Download 3.3.33"' in s:
    # Actualización incremental: conserva DivaScans/NewXToon5 y añade Manhuako.
    parse_marker = '    if host in ("m.comic.naver.com", "comic.naver.com"):\\n'
    parse_block = '''    if host in ("manhuako.net", "www.manhuako.net"):
        path = parsed.path.rstrip("/")
        if path in ("", "/"):
            raise ValueError("Manhuako: pega el enlace de una obra /manga/nombre o el de un capítulo.")
        chapter_match = re.match(r"^/manga/([^/]+)/capitulo-([^/]+)$", path, re.I)
        series_match = re.match(r"^/manga/([^/]+)$", path, re.I)
        if chapter_match:
            return {"provider": "manhuako", "url": value, "slug": chapter_match.group(1), "chapter_id": chapter_match.group(2), "chapter_only": True}
        if series_match:
            return {"provider": "manhuako", "url": value.split("?")[0].rstrip("/") + "/", "slug": series_match.group(1)}
        raise ValueError("Manhuako: formato de enlace no reconocido.")
'''
    assert parse_marker in s, "No se encontró el punto de parseo."
    s = s.replace(parse_marker, parse_block + parse_marker, 1)
    discover_marker = '    if provider in ("naver_webtoon", "line_webtoon"):\\n'
    discover_block = '''    if provider == "manhuako":
        if series_info.get("chapter_only"):
            chapter_id = series_info["chapter_id"]
            series_url = f"https://manhuako.net/manga/{series_info['slug']}/"
            return [{"provider": provider, "url": series_info["url"], "series": series_info["slug"], "chapter": chapter_id,
                     "chapter_id": chapter_id, "label": f"Capítulo {chapter_id}", "free": True, "price": 0, "referer": series_url}]
        response = requests.get(series_url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"}, timeout=40)
        if response.status_code in (401, 403, 451):
            raise RuntimeError(f"Manhuako: acceso rechazado (HTTP {response.status_code}).")
        response.raise_for_status()
        parser = _LinkHTMLParser(); parser.feed(response.text)
        from urllib.parse import urljoin
        links = list(parser.links)
        pattern = rf"(?:https?://(?:www\\\\.)?manhuako\\\\.net)?/manga/{re.escape(series_info['slug'])}/capitulo-([^\\\\x22\\\\x27<>\\\\s?#]+)"
        for chapter_id in re.findall(pattern, response.text, re.I):
            links.append((f"/manga/{series_info['slug']}/capitulo-{chapter_id}", ""))
        found = {}
        for href, label_text in links:
            full = urljoin(series_url, htmlmod.unescape(href))
            parsed_link = urlparse(full)
            if (parsed_link.hostname or "").lower().removeprefix("www.") != "manhuako.net":
                continue
            match = re.match(rf"^/manga/{re.escape(series_info['slug'])}/capitulo-([^/]+)$", parsed_link.path.rstrip("/"), re.I)
            if not match:
                continue
            chapter_id = match.group(1)
            label = re.sub(r"\\\\s+", " ", label_text).strip() or f"Capítulo {chapter_id}"
            found.setdefault(parsed_link.path.rstrip("/"), {"provider": provider, "url": full, "series": series_info["slug"],
                "chapter": chapter_id, "chapter_id": chapter_id, "label": label, "free": True, "price": 0, "referer": series_url})
        if not found:
            raise RuntimeError("Manhuako: no se encontraron capítulos en la página de la obra.")
        return sorted(found.values(), key=_chapter_sort_key)

'''
    assert discover_marker in s, "No se encontró el punto de descubrimiento."
    s = s.replace(discover_marker, discover_block + discover_marker, 1)
    image_marker = '        if item.get("provider") in ("naver_webtoon", "line_webtoon"):\\n'
    image_block = '''        if item.get("provider") == "manhuako":
            response = requests.get(item["url"], headers={"User-Agent": USER_AGENT, "Referer": item.get("referer") or "https://manhuako.net/",
                "Accept": "text/html,application/xhtml+xml,image/avif,image/webp,*/*"}, timeout=(15, 45))
            if response.status_code in (401, 403, 451):
                raise RuntimeError(f"Manhuako: capítulo no accesible (HTTP {response.status_code}).")
            response.raise_for_status()
            parser = _GenericChapterImageParser(); parser.feed(response.text)
            urls = []
            from urllib.parse import urljoin
            for raw in parser.urls:
                full = urljoin(item["url"], htmlmod.unescape(raw))
                parsed_img = urlparse(full)
                if parsed_img.scheme in ("http", "https") and re.search(r"\\\\.(?:jpe?g|png|webp|avif)(?:[?#]|$)", parsed_img.path, re.I) and full not in urls:
                    urls.append(full)
            if not urls:
                raise RuntimeError("Manhuako: no encontré imágenes del capítulo en el HTML inicial. Si el lector las carga dinámicamente, necesitaré un HAR del capítulo para completar el extractor.")
            return urls
'''
    assert image_marker in s, "No se encontró el punto de extracción de imágenes."
    s = s.replace(image_marker, image_block + image_marker, 1)
    s = s.replace('APP_NAME = "Sabry Download 3.3.33"', 'APP_NAME = "Sabry Download 3.3.34"', 1)
    s = s.replace("DivaScans, NewXToon5, Naver Webtoon", "DivaScans, NewXToon5, Manhuako, Naver Webtoon")
    s = s.replace("DivaScans · NewXToon5 · Naver", "DivaScans · NewXToon5 · Manhuako · Naver")
    path.write_text(s, encoding="utf-8")
    print("Manhuako agregado.")
    raise SystemExit(0)
if 'APP_NAME = "Sabry Download 3.3.33"' in s:
    print('DivaScans/NewXToon5 ya están aplicados.')
    raise SystemExit(0)
s = s.replace('APP_NAME = "Sabry Download 3.3.32"', 'APP_NAME = "Sabry Download 3.3.33"', 1)

marker = '    if host in ("m.comic.naver.com", "comic.naver.com"):\n'
block = '''    if host in ("divascans.org", "www.divascans.org"):
        path = parsed.path.rstrip("/")
        chapter_match = re.match(r"^/series/comic/([^/]+)/chapter/([^/]+)$", path, re.I)
        series_match = re.match(r"^/series/comic/([^/]+)$", path, re.I)
        if chapter_match:
            return {"provider": "divascans", "url": value, "slug": chapter_match.group(1),
                    "chapter_id": chapter_match.group(2), "chapter_only": True}
        if series_match:
            return {"provider": "divascans", "url": value.rstrip("/") + "/", "slug": series_match.group(1)}
        raise ValueError("DivaScans: pega el enlace /series/comic/nombre o el de un capítulo.")
    if host in ("newxtoon5.com", "www.newxtoon5.com"):
        path = parsed.path.rstrip("/")
        chapter_match = re.match(r"^/comics/(\d+)/chapters/([^/]+)$", path, re.I)
        series_match = re.match(r"^/comics/(\d+)$", path, re.I)
        if chapter_match:
            return {"provider": "newxtoon5", "url": value, "comic_id": chapter_match.group(1),
                    "chapter_id": chapter_match.group(2), "chapter_only": True}
        if series_match:
            return {"provider": "newxtoon5", "url": value.rstrip("/") + "/", "comic_id": series_match.group(1)}
        raise ValueError("NewXToon5: pega el enlace de una serie /comics/ID o un capítulo /comics/ID/chapters/ID. El enlace /comics es solo el catálogo.")
'''
assert marker in s, 'No se encontró el punto de inserción para los sitios.'
s = s.replace(marker, block + marker, 1)
s = s.replace('Sitio no compatible. Admitidos: Omega Scans, Manhwa18, MangaDistrict, Manga18FX, Naver Webtoon, LINE WEBTOON y MangaDex.', 'Sitio no compatible. Admitidos: Omega Scans, Manhwa18, MangaDistrict, Manga18FX, DivaScans, NewXToon5, Naver Webtoon, LINE WEBTOON y MangaDex.', 1)

marker = '\n\n\nclass _MangaDistrictImageParser(HTMLParser):'
block = r'''

class _GenericChapterImageParser(HTMLParser):
    """Recoge imágenes visibles de lectores Next.js/React y HTML tradicional."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = []
        self.script_depth = 0
        self.script_text = []

    def _add(self, value):
        if not value:
            return
        value = htmlmod.unescape(str(value)).strip().replace("\\u0026", "&").replace("\\/", "/")
        if value.startswith(("data:", "blob:", "javascript:")):
            return
        if value.startswith("//"):
            value = "https:" + value
        low = value.lower()
        if any(word in low for word in ("avatar", "logo", "favicon", "spinner", "loading", "thumbnail", "/thumb", "banner", "/ads/")):
            return
        if re.search(r"\.(?:jpe?g|png|webp|avif)(?:[?#]|$)", low) or any(k in low for k in ("/image/", "/images/", "/uploads/", "cloudinary", "imgix")):
            if value not in self.urls:
                self.urls.append(value)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        tag = tag.lower()
        if tag == "img":
            for key in ("data-src", "data-original", "data-lazy-src", "data-url", "src"):
                if attrs.get(key):
                    self._add(attrs[key]); break
            if attrs.get("srcset"):
                candidate = attrs["srcset"].split(",")[-1].strip().split()[0]
                self._add(candidate)
        elif tag == "source":
            value = attrs.get("src") or attrs.get("data-src") or attrs.get("srcset")
            if value:
                self._add(value.split(",")[-1].strip().split()[0])
        elif tag == "script" and (attrs.get("type") or "").lower() in ("application/json", "application/ld+json"):
            self.script_depth += 1
            self.script_text = []

    def handle_data(self, data):
        if self.script_depth:
            self.script_text.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "script" and self.script_depth:
            raw = "".join(self.script_text)
            self.script_depth = 0
            self.script_text = []
            try:
                payload = json.loads(raw)
            except Exception:
                return
            def walk(node, key=""):
                if isinstance(node, dict):
                    for k, value in node.items():
                        walk(value, str(k).lower())
                elif isinstance(node, list):
                    for value in node:
                        walk(value, key)
                elif isinstance(node, str) and any(term in key for term in ("image", "page", "src", "url", "content")):
                    self._add(node)
            walk(payload)
'''
assert marker in s, 'No se encontró el punto para el parser de imágenes.'
s = s.replace(marker, block + marker, 1)

marker = '    if provider in ("naver_webtoon", "line_webtoon"):\n'
block = '''    if provider in ("divascans", "newxtoon5"):
        site_name = "DivaScans" if provider == "divascans" else "NewXToon5"
        if series_info.get("chapter_only"):
            if provider == "divascans":
                chapter_id = series_info["chapter_id"]
                series_url = f"https://divascans.org/series/comic/{series_info['slug']}/"
                chapter_url = series_info["url"]
                chapter_no = chapter_id
            else:
                chapter_id = series_info["chapter_id"]
                series_url = f"https://newxtoon5.com/comics/{series_info['comic_id']}/"
                chapter_url = series_info["url"]
                chapter_no = chapter_id
            label = f"Capítulo {chapter_no}" if provider == "divascans" else f"Capítulo (ID {chapter_no})"
            return [{"provider": provider, "url": chapter_url, "series": series_info.get("slug") or series_info.get("comic_id"),
                     "chapter": chapter_no if provider == "divascans" else "", "chapter_id": chapter_no,
                     "label": label, "free": True, "price": 0, "referer": series_url}]
        response = requests.get(series_url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"}, timeout=40)
        if response.status_code in (401, 403, 451):
            raise RuntimeError(f"{site_name}: el sitio rechazó el acceso (HTTP {response.status_code}). Puede existir una restricción regional o de acceso. Sabry no usa VPN, proxies ni métodos para saltarla.")
        response.raise_for_status()
        parser = _LinkHTMLParser(); parser.feed(response.text)
        from urllib.parse import urljoin
        # Algunas vistas Next.js serializan los href en JSON además del HTML.
        # Recuperamos esos enlaces públicos sin fabricar IDs ni probar consecutivos.
        links = list(parser.links)
        if provider == "divascans":
            pattern = rf"(?:https?://(?:www\\.)?divascans\\.org)?/series/comic/{re.escape(series_info['slug'])}/chapter/([^\\x22\\x27<>\\s]+)"
        else:
            pattern = rf"(?:https?://(?:www\\.)?newxtoon5\\.com)?/comics/{re.escape(series_info['comic_id'])}/chapters/([^\\x22\\x27<>\\s]+)"
        for candidate in re.findall(pattern, response.text, re.I):
            if provider == "divascans":
                links.append((f"/series/comic/{series_info['slug']}/chapter/{candidate}", ""))
            else:
                links.append((f"/comics/{series_info['comic_id']}/chapters/{candidate}", ""))
        found = {}
        for href, text in links:
            full = urljoin(series_url, htmlmod.unescape(href))
            parsed_link = urlparse(full)
            link_host = (parsed_link.hostname or "").lower().removeprefix("www.")
            path = parsed_link.path.rstrip("/")
            if provider == "divascans":
                if link_host != "divascans.org":
                    continue
                match = re.match(rf"^/series/comic/{re.escape(series_info['slug'])}/chapter/([^/]+)$", path, re.I)
            else:
                if link_host != "newxtoon5.com":
                    continue
                match = re.match(rf"^/comics/{re.escape(series_info['comic_id'])}/chapters/([^/]+)$", path, re.I)
            if not match:
                continue
            chapter_id = match.group(1)
            label = re.sub(r"\\s+", " ", text).strip()
            number_match = re.search(r"(?:chapter|chap(?:ter)?|ep(?:isode)?|cap(?:itulo)?)\\s*[-:#.]?\\s*(\\d+(?:\\.\\d+)?)", label, re.I)
            number = number_match.group(1) if number_match else (chapter_id if provider == "divascans" else "")
            if not label:
                label = f"Capítulo {number}" if number else f"Capítulo (ID {chapter_id})"
            key = full.split("#")[0]
            if key in found:
                continue
            found[key] = {"provider": provider, "url": full, "series": series_info.get("slug") or series_info.get("comic_id"),
                "chapter": number, "chapter_id": chapter_id, "sequence": len(found), "label": label, "free": True, "price": 0, "referer": series_url}
        result = sorted(found.values(), key=_chapter_sort_key)
        if not result:
            raise RuntimeError(f"{site_name}: no se detectaron capítulos en la lista pública de la serie. Comprueba que la serie esté visible desde tu conexión o que la web no haya cambiado.")
        return result

'''
assert marker in s, 'No se encontró el punto para descubrimiento de capítulos.'
s = s.replace(marker, block + marker, 1)

marker = '        if item.get("provider") in ("naver_webtoon", "line_webtoon"):\n'
block = '''        if item.get("provider") in ("divascans", "newxtoon5"):
            provider = item["provider"]
            site_name = "DivaScans" if provider == "divascans" else "NewXToon5"
            response = requests.get(item["url"], headers={"User-Agent": USER_AGENT, "Referer": item.get("referer") or item["url"],
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"}, timeout=(15, 45))
            if response.status_code in (401, 403, 451):
                raise RuntimeError(f"{site_name}: el capítulo no está accesible desde esta conexión (HTTP {response.status_code}). No se intentará usar VPN, proxy ni saltar restricciones regionales.")
            response.raise_for_status()
            parser = _GenericChapterImageParser(); parser.feed(response.text)
            urls = []
            from urllib.parse import urljoin
            # DivaScans inserta el listado completo de páginas en el payload
            # Flight de Next.js (self.__next_f.push), no como etiquetas <img>.
            # Extraer imageUrl del HTML inicial evita quedarse con las 2-3
            # imágenes que el navegador prioriza para el primer render.
            if provider == "divascans":
                embedded = re.findall(r'https?://media\\.divascans\\.org/[^\\s"\\\\<>]+', response.text, re.I)
                seen_paths = set()
                for src in embedded:
                    full = htmlmod.unescape(src).replace("\\\\u0026", "&").replace("\\\\/", "/").rstrip("),;")
                    parsed = urlparse(full)
                    path_lower = parsed.path.lower()
                    if parsed.scheme not in ("http", "https") or parsed.hostname != "media.divascans.org":
                        continue
                    if not re.search(r"\\.(?:jpe?g|png|webp|avif)$", path_lower):
                        continue
                    # Ignorar query strings al deduplicar, conservando la primera URL.
                    identity = (parsed.hostname, parsed.path)
                    if identity not in seen_paths:
                        seen_paths.add(identity)
                        urls.append(full)
            for src in parser.urls:
                full = urljoin(item["url"], htmlmod.unescape(src))
                parsed = urlparse(full)
                if parsed.scheme in ("http", "https") and full not in urls:
                    urls.append(full)
            if not urls:
                raise RuntimeError(f"{site_name}: no encontré imágenes públicas en el HTML del capítulo. Si la web las carga mediante un lector privado o cambia su estructura, hará falta adaptar el extractor.")
            return urls
'''
assert marker in s, 'No se encontró el punto para extracción de imágenes.'
s = s.replace(marker, block + marker, 1)
s = s.replace('Omega Scans · Manhwa18 · MangaDistrict · Manga18FX · Naver · LINE · MangaDex', 'Omega Scans · Manhwa18 · MangaDistrict · Manga18FX · DivaScans · NewXToon5 · Naver · LINE · MangaDex', 1)

old = '''def _chapter_sort_key(item):
    match = re.search(r"chapter[-/ ]?([0-9]+(?:\\.[0-9]+)?)", item.get("url", "") + " " + item.get("label", ""), re.I)
    return (float(match.group(1)) if match else -1.0, item.get("label", "").lower())
'''
new = '''def _chapter_sort_key(item):
    # NewXToon5 usa IDs internos no consecutivos. Solo se ordena por el número
    # que aparece en el texto del capítulo; si no existe, se conserva el orden
    # publicado por la página y jamás se calcula ID + 1.
    value = str(item.get("chapter", "")).strip()
    try:
        return (0, float(value), item.get("label", "").lower())
    except (TypeError, ValueError):
        return (1, int(item.get("sequence", 0)), item.get("label", "").lower())
'''
assert old in s, 'No se encontró el orden de capítulos original.'
s = s.replace(old, new, 1)
s = s.replace("safe_label = f\"{safe_label}_{item['chapter']}\"", "safe_label = f\"{safe_label}_{item.get('chapter') or item.get('chapter_id') or idx}\"", 1)
path.write_text(s, encoding='utf-8')
print('Parche 3.3.33 aplicado.')
