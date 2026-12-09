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

      const center = (WM.store.db && WM.store.db.city.center) || [52.2297, 21.0122];
      this.map = L.map(el, {
        center,
        zoom: 12,
        zoomControl: false,
        attributionControl: true,
        preferCanvas: false,
        scrollWheelZoom: true,
      });
      this.layer.addTo(this.map);
      this.routeLayer.addTo(this.map);
      L.control.scale({ imperial: false, position: "bottomright" }).addTo(this.map);

      this.map.on("moveend zoomend", () => this._debouncedRender());
      this.map.on("popupopen", (e) => {
        const btn = e.popup.getElement().querySelector("[data-open]");
        if (btn) btn.addEventListener("click", () => WM.ui && WM.ui.openLocation(btn.getAttribute("data-open")));
      });

      this._applyTheme((document.documentElement.dataset.theme) || "midnight");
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
      this.tiles.addTo(this.map);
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
      this._note("Kafelki mapy niedostępne — działa tryb wektorowy (markery i trasy)", 9000);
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

    setTheme(theme) { this._applyTheme(theme); }

    destroy() {
      if (this.map) { this.map.remove(); this.map = null; }
    }
  }

  WM.MapView = MapView;
  WM.TILES = TILES;
})();
