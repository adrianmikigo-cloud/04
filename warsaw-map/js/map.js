/* ============================================================================
   WARSAW MAP — warstwa mapy
   Leaflet 1.9.4 (lokalnie w assets/vendor/leaflet). Trzy źródła kafelków
   z automatycznym fallbackiem, własne markery, klastrowanie w JS, trasy.
   Ujawnia window.WM.MapView.
   ========================================================================== */
(function () {
  "use strict";
  const WM = (window.WM = window.WM || {});
  const L = window.L;

  const TILES = [
    {
      id: "osm",
      name: "OpenStreetMap",
      url: "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
      opts: { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' },
    },
    {
      id: "carto-dark",
      name: "CARTO dark",
      url: "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png",
      opts: { maxZoom: 19, subdomains: "abcd", attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/attributions">CARTO</a>' },
    },
    {
      id: "carto-light",
      name: "CARTO light",
      url: "https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png",
      opts: { maxZoom: 19, subdomains: "abcd", attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/attributions">CARTO</a>' },
    },
  ];

  function pinIcon(cat, opts) {
    const o = opts || {};
    const cls = "wm-marker" + (o.fiction ? " is-fiction" : "") + (o.active ? " is-active" : "");
    const glyph = (cat && cat.glyph) || "•";
    return L.divIcon({
      className: cls,
      html: '<div class="wm-pin"><span>' + glyph + "</span></div>",
      iconSize: [28, 28],
      iconAnchor: [14, 26],
      popupAnchor: [0, -24],
    });
  }

  class MapView {
    constructor(el, opts) {
      this.el = el;
      this.opts = opts || {};
      this.markers = new Map();
      this.layer = L.layerGroup();
      this.routeLayer = L.layerGroup();
      this.tileErrors = 0;
      this.tileIdx = 0;
      this.active = null;
      this.mode = "offline";   // start offline: granice dzielnic renderują się bez sieci
      this.forced = false;     // użytkownik wymusił tryb ręcznie
      this.districtLayer = null;

      const center = (WM.store.db && WM.store.db.city.center) || [52.2297, 21.0122];
      this.map = L.map(el, {
        center,
        zoom: 12,
        zoomControl: false,
        attributionControl: true,
        preferCanvas: false,
        scrollWheelZoom: true,
      });
      this.vector = L.layerGroup().addTo(this.map);
      this.labels = L.layerGroup().addTo(this.map);
      this.layer.addTo(this.map);
      this.routeLayer.addTo(this.map);
      L.control.scale({ imperial: false, position: "bottomright" }).addTo(this.map);

      this.map.on("moveend zoomend", () => this._debouncedRender());
      this.map.on("popupopen", (e) => {
        const btn = e.popup.getElement().querySelector("[data-open]");
        if (btn) btn.addEventListener("click", () => WM.ui && WM.ui.openLocation(btn.getAttribute("data-open")));
      });

      this._loadDistricts();
      this._applyTheme((document.documentElement.dataset.theme) || "midnight");
      this._note("Tryb offline — granice dzielnic z repo, bez klucza API", 4200);
    }

    /* ── granice dzielnic (działają bez sieci i bez klucza) ────────── */
    _colors() {
      const cs = getComputedStyle(document.documentElement);
      const v = (n, fb) => (cs.getPropertyValue(n) || "").trim() || fb;
      return { accent: v("--accent", "#d4a44c"), ink: v("--ink-3", "#8b867c"),
               panel: v("--panel", "#11141a") };
    }

    _styleVector(feature) {
      const c = this._colors();
      const offline = this.mode === "offline";
      const n = feature && feature.__wmIndex != null ? feature.__wmIndex : 0;
      return {
        color: c.accent,
        weight: offline ? 1.2 : 0.8,
        opacity: offline ? 0.9 : 0.45,
        fillColor: c.accent,
        // naprzemienne wypełnienie — dzielnice czytelnie się rozdzielają
        fillOpacity: offline ? (n % 2 ? 0.1 : 0.05) : 0.0,
        fillRule: "evenodd",
      };
    }

    _styleRiver() {
      return { color: "#3f7fa6", weight: 7, opacity: this.mode === "offline" ? 0.5 : 0.55, lineCap: "round", lineJoin: "round" };
    }

    async _loadDistricts() {
      try {
        const [resDistricts, resRiver] = await Promise.all([
          fetch("data/warszawa-dzielnice.geojson", { cache: "force-cache" }),
          fetch("data/wisla.geojson", { cache: "force-cache" }),
        ]);
        if (!resDistricts.ok) throw new Error("dzielnice: HTTP " + resDistricts.status);
        const gj = await resDistricts.json();
        this.districtsGeo = gj;

        // rzeka pod dzielnicami — czytelny punkt orientacyjny bez kafelków
        if (resRiver.ok) {
          const river = await resRiver.json();
          this.riverLayer = L.geoJSON(river, {
            style: () => this._styleRiver(),
            interactive: false,
            pane: "tilePane",
          }).addTo(this.vector);
        }

        gj.features.forEach((f, i) => { f.__wmIndex = i; });
        this.districtLayer = L.geoJSON(gj, {
          style: (f) => this._styleVector(f),
          pane: "tilePane",
          onEachFeature: (f, layer) => {
            const name = f.properties && f.properties.name;
            if (!name || name === "Warszawa") return;
            layer.bindTooltip(name, { sticky: true, className: "wm-district-tip" });
            layer.on("click", () => {
              const b = layer.getBounds();
              if (b && b.isValid()) this.map.fitBounds(b, { padding: [24, 24], maxZoom: 13 });
            });
          },
        }).addTo(this.vector);
        this._drawLabels();
        this.setOffline(this.mode === "offline", true);
      } catch (err) {
        console.warn("[WARSAW MAP] granice dzielnic niedostępne:", err.message);
      }
    }

    _drawLabels() {
      const c = this._colors();
      const feats = (this.districtsGeo && this.districtsGeo.features) || [];
      this.labels.clearLayers();
      feats.forEach((f) => {
        const name = f.properties && f.properties.name;
        if (!name || name === "Warszawa") return;
        const geom = f.geometry;
        if (!geom || !geom.coordinates) return;
        // środek największego pierścienia — wystarczy do etykiety
        let best = null, bestLen = 0;
        const rings = (geom.type === "Polygon" ? [geom.coordinates] : geom.coordinates).flat();
        rings.forEach((ring) => {
          if (ring.length > bestLen) { best = ring; bestLen = ring.length; }
        });
        if (!best) return;
        let lat = 0, lng = 0;
        best.forEach((pt) => { lat += pt[1]; lng += pt[0]; });
        lat /= best.length; lng /= best.length;
        const icon = L.divIcon({
          className: "wm-district-label",
          html: "<span>" + name + "</span>",
          iconSize: [0, 0],
          iconAnchor: [0, 0],
        });
        L.marker([lat, lng], { icon, interactive: false, keyboard: false }).addTo(this.labels);
      });
    }

    /** Włącza/wyłącza tryb offline (granice zamiast kafelków). */
    setOffline(on, silent) {
      this.mode = on ? "offline" : "online";
      if (on) {
        if (this.tiles) this.map.removeLayer(this.tiles);
      } else if (this.tiles) {
        this.tiles.addTo(this.map);
      }
      if (this.districtLayer) this.districtLayer.setStyle((f) => this._styleVector(f));
      if (this.riverLayer) this.riverLayer.setStyle(this._styleRiver());
      if (this.labels) this.labels.eachLayer((l) => { if (l.getElement) { const el = l.getElement(); if (el) el.style.opacity = on ? "1" : ".55"; } });
      if (!silent) this._note(on ? "Mapa offline — granice dzielnic z repo" : "Kafelki online — OpenStreetMap / CARTO", 2600);
    }

    /* ── kafelki + fallback ─────────────────────────────────────────── */
    _applyTheme(theme) {
      const light = theme === "warm" || theme === "ivory";
      this.tileIdx = light ? 2 : 1;
      this.tileErrors = 0;
      this._mountTiles();
    }

    _mountTiles() {
      if (this.tiles) { this.map.removeLayer(this.tiles); this.tiles = null; }
      const cfg = TILES[this.tileIdx];
      this.tiles = L.tileLayer(cfg.url, Object.assign({ detectRetina: true }, cfg.opts));
      this.tiles.on("tileerror", () => this._onTileError());
      this.tiles.on("tileload", () => this._onTileLoad());
      if (this.mode === "online") this.tiles.addTo(this.map);
    }

    _onTileLoad() {
      if (this.mode !== "offline" || this.forced) return;
      this.mode = "online";
      this.tiles.addTo(this.map);
      if (this.districtLayer) this.districtLayer.setStyle((f) => this._styleVector(f));
      if (this.riverLayer) this.riverLayer.setStyle(this._styleRiver());
      this._note("Kafelki załadowane — tryb online", 2400);
    }

    _onTileError() {
      this.tileErrors++;
      if (this.tileErrors === 6) {
        // pierwsze źródło pada — próba zapasowego
        if (this.tileIdx !== 0) {
          this.tileIdx = 0;
          this.tileErrors = 0;
          this._mountTiles();
          this._note("Kafelki mapy: przełączono na OpenStreetMap", 2600);
        } else {
          this._fail();
        }
      } else if (this.tileErrors > 18 && this.tileIdx === 0) {
        this._fail();
      }
    }

    _fail() {
      const box = this.el.parentElement;
      if (box) box.classList.add("tiles-failed");
      this.el.classList.add("leaflet-tiles-failed");
      this.setOffline(true);
      this._note("Kafelki niedostępne — pracuję na granicach dzielnic z repo (bez klucza API)", 9000);
    }

    _note(text, ms) {
      const box = this.el.parentElement && this.el.parentElement.querySelector(".map-note");
      if (!box) return;
      box.innerHTML = "<b>MAPA</b> " + text;
      box.classList.add("show");
      clearTimeout(this._noteT);
      this._noteT = setTimeout(() => box.classList.remove("show"), ms || 3000);
    }

    /* ── markery ────────────────────────────────────────────────────── */
    setData(list) {
      this.data = list;
      this.render();
    }

    _debouncedRender() {
      clearTimeout(this._rt);
      this._rt = setTimeout(() => this.render(), 90);
    }

    render() {
      const list = (this.data || []).filter((l) => !this.opts.filter || this.opts.filter(l));
      this.layer.clearLayers();
      this.markers.clear();
      const z = this.map.getZoom();
      const cluster = z < 15;

      if (cluster) {
        const cells = new Map();
        list.forEach((l) => {
          const p = this.map.latLngToContainerPoint([l.lat, l.lng]);
          const key = Math.round(p.x / 54) + "|" + Math.round(p.y / 54);
          if (!cells.has(key)) cells.set(key, { items: [], lat: 0, lng: 0 });
          const c = cells.get(key);
          c.items.push(l); c.lat += l.lat; c.lng += l.lng;
        });
        cells.forEach((c) => {
          const lat = c.lat / c.items.length, lng = c.lng / c.items.length;
          if (c.items.length === 1) { this._add(c.items[0]); return; }
          const icon = L.divIcon({ className: "wm-cluster", html: "<div>" + c.items.length + "</div>", iconSize: [34, 34], iconAnchor: [17, 17] });
          const m = L.marker([lat, lng], { icon });
          m.on("click", () => this.map.setView([lat, lng], Math.min(z + 2, 16), { animate: true }));
          m.addTo(this.layer);
        });
      } else {
        list.forEach((l) => this._add(l));
      }
      this._syncActive();
    }

    _add(l) {
      const cat = l._cat || {};
      const m = L.marker([l.lat, l.lng], {
        icon: pinIcon(cat, { fiction: l.precision === "fiction" }),
        title: l.name_pl,
        riseOnHover: true,
      });
      m.on("click", () => {
        WM.ui && WM.ui.openLocation(l.id, { fromMap: true });
        this.setActive(l.id);
      });
      m.bindPopup(this._popup(l), { closeButton: true, minWidth: 220, maxWidth: 240 });
      m.addTo(this.layer);
      this.markers.set(l.id, m);
    }

    _popup(l) {
      const cat = l._cat || {};
      const img = l.image ? '<img src="' + l.image + '" alt="" style="width:100%;height:92px;object-fit:cover">' : "";
      return '<div class="pp">' + img +
        '<span class="cat">' + (cat.glyph || "") + " " + (cat.name_pl || "") + (l.precision === "fiction" ? " · fikcja" : "") + "</span>" +
        "<h4>" + l.name_pl + "</h4>" +
        "<p>" + (l.address_pl || "") + " · " + (l.district || "") + "</p>" +
        '<button type="button" data-open="' + l.id + '">Otwórz kartę miejsca</button>' +
        "</div>";
    }

    setActive(id) {
      this.active = id;
      this.markers.forEach((m, mid) => {
        const el = m.getElement();
        if (el) el.classList.toggle("is-active", mid === id);
      });
    }

    _syncActive() {
      if (!this.active) return;
      this.setActive(this.active);
    }

    /* ── trasy ──────────────────────────────────────────────────────── */
    showRoute(route) {
      this.routeLayer.clearLayers();
      if (!route) return;
      const pts = route.stops.map((s) => {
        const l = WM.store.byId(s.locationId);
        return l ? [l.lat, l.lng] : null;
      }).filter(Boolean);
      if (pts.length > 1) {
        L.polyline(pts, {
          color: getComputedStyle(document.documentElement).getPropertyValue("--accent").trim() || "#d4a44c",
          weight: 2.5, opacity: .85, dashArray: "6 8", lineCap: "round",
        }).addTo(this.routeLayer);
      }
      route.stops.forEach((s, i) => {
        const l = WM.store.byId(s.locationId);
        if (!l) return;
        const icon = L.divIcon({
          className: "wm-cluster",
          html: "<div>" + (i + 1) + "</div>",
          iconSize: [26, 26], iconAnchor: [13, 13],
        });
        L.marker([l.lat, l.lng], { icon }).addTo(this.routeLayer)
          .bindPopup('<div class="pp"><span class="cat">Przystanek ' + (i + 1) + " · " + route.name_pl + "</span><h4>" + l.name_pl + "</h4><p>" + (s.note_pl || "") + "</p></div>");
      });
      const bounds = L.latLngBounds(pts);
      this.map.fitBounds(bounds, { padding: [56, 56], maxZoom: 13 });
    }

    clearRoute() { this.routeLayer.clearLayers(); }

    flyTo(l, zoom) {
      this.map.flyTo([l.lat, l.lng], zoom || 15, { duration: 1.1 });
    }

    fitAll() {
      const list = (this.data || []).filter((l) => !this.opts.filter || this.opts.filter(l));
      if (!list.length) return;
      this.map.fitBounds(L.latLngBounds(list.map((l) => [l.lat, l.lng])), { padding: [48, 48], maxZoom: 13 });
    }

    setTheme(theme) {
      this._applyTheme(theme);
      if (this.districtLayer) this.districtLayer.setStyle((f) => this._styleVector(f));
      if (this.riverLayer) this.riverLayer.setStyle(this._styleRiver());
      if (this.labels) this.labels.eachLayer((l) => { const el = l.getElement && l.getElement(); if (el) el.style.color = ""; });
    }

    destroy() {
      if (this.map) { this.map.remove(); this.map = null; }
    }
  }

  WM.MapView = MapView;
  WM.TILES = TILES;
})();
