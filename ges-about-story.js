(function () {
  'use strict';

  function initializeStoryMap() {
  const mapElement = document.getElementById('gesCoverageLeafletMap');
  if (!mapElement) return;
  if (mapElement.dataset.mapInitialized === 'true' || mapElement.dataset.mapInitializing === 'true') {
    window.setTimeout(() => {
      if (mapElement._gesLeafletMap) mapElement._gesLeafletMap.invalidateSize();
      if (mapElement._gesGoogleMap && window.google && google.maps) google.maps.event.trigger(mapElement._gesGoogleMap, 'resize');
    }, 100);
    return;
  }
  mapElement.dataset.mapInitializing = 'true';

  // A Google Maps JavaScript API key can be supplied through the data attribute
  // on #gesCoverageLeafletMap. Keep it restricted to the production website.
  const googleMapsApiKey = (mapElement.dataset.googleMapsApiKey || '').trim();
  const providerLabel = document.getElementById('gesMapProvider');
  const caption = document.getElementById('gesStoryMapCaption');
  const fitButton = document.getElementById('gesMapFitAll');
  const provinceButtons = Array.from(document.querySelectorAll('.story-province-jump'));

  const locations = [
    { name: 'Kabul', city: 'Kabul', coords: { lat: 34.5281, lng: 69.1723 } },
    { name: 'Parwan', city: 'Charikar', coords: { lat: 35.01306, lng: 69.16889 } },
    { name: 'Balkh', city: 'Mazar-e Sharif', coords: { lat: 36.7090, lng: 67.1109 } },
    { name: 'Herat', city: 'Herat', coords: { lat: 34.3482, lng: 62.1997 } },
    { name: 'Kandahar', city: 'Kandahar', coords: { lat: 31.6133, lng: 65.7101 } },
    { name: 'Badakhshan', city: 'Faizabad', coords: { lat: 37.1167, lng: 70.5800 } }
  ];

  const googleMapsUrl = (location) =>
    'https://www.google.com/maps/search/?api=1&query=' +
    encodeURIComponent(location.city + ', ' + location.name + ' Province, Afghanistan');

  function setActiveProvince(name) {
    provinceButtons.forEach((button) => {
      const active = button.dataset.province === name;
      button.classList.toggle('is-active', active);
      button.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
  }

  function clearActiveProvince() {
    provinceButtons.forEach((button) => {
      button.classList.remove('is-active');
      button.setAttribute('aria-pressed', 'false');
    });
  }

  function updateCaption(location) {
    if (!caption) return;
    caption.textContent = location
      ? 'Selected: ' + location.name + ' · ' + location.city + ', Afghanistan'
      : 'All six provincial locations · Afghanistan';
  }

  function setProviderLabel(text) {
    if (providerLabel) {
      providerLabel.innerHTML = '<i aria-hidden="true"></i> ' + text;
    }
  }

  function showMapFallback() {
    mapElement.innerHTML = '<div class="ges-map-fallback">The interactive map could not be loaded. Check your internet connection, or open Afghanistan in Google Maps. <a href="https://www.google.com/maps/search/?api=1&amp;query=Afghanistan" target="_blank" rel="noopener noreferrer">Open Google Maps ↗</a></div>';
    mapElement.dataset.mapInitialized = 'true';
    delete mapElement.dataset.mapInitializing;
    setProviderLabel('Map temporarily unavailable');
  }

  function initializeGoogleMap() {
    if (!window.google || !window.google.maps || !window.google.maps.OverlayView) {
      throw new Error('Google Maps JavaScript API did not initialize.');
    }

    const map = new google.maps.Map(mapElement, {
      center: { lat: 34.5, lng: 66.0 },
      zoom: 5,
      minZoom: 4,
      maxZoom: 14,
      mapTypeId: 'roadmap',
      gestureHandling: 'greedy',
      zoomControl: true,
      fullscreenControl: true,
      streetViewControl: false,
      mapTypeControl: false,
      clickableIcons: false
    });

    const bounds = new google.maps.LatLngBounds();
    const infoWindow = new google.maps.InfoWindow();
    const markerInstances = {};

    class AnimatedProvinceMarker extends google.maps.OverlayView {
      constructor(location) {
        super();
        this.location = location;
        this.position = new google.maps.LatLng(location.coords.lat, location.coords.lng);
        this.element = null;
        this.setMap(map);
      }

      onAdd() {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'ges-google-pulse-marker';
        button.setAttribute('aria-label', locationLabel(this.location));
        button.title = locationLabel(this.location);
        button.innerHTML = '<span class="ges-map-marker-pulse" aria-hidden="true"><span class="ges-map-marker-core"></span></span>';
        button.addEventListener('click', () => openLocation(this.location));
        this.element = button;
        this.getPanes().overlayMouseTarget.appendChild(button);
      }

      draw() {
        if (!this.element) return;
        const point = this.getProjection().fromLatLngToDivPixel(this.position);
        if (!point) return;
        this.element.style.left = point.x + 'px';
        this.element.style.top = point.y + 'px';
      }

      onRemove() {
        if (this.element) this.element.remove();
        this.element = null;
      }
    }

    function locationLabel(location) {
      return location.name + ' Province · ' + location.city + ', Afghanistan';
    }

    function openLocation(location) {
      map.panTo(location.coords);
      map.setZoom(Math.max(map.getZoom() || 5, 8));
      setActiveProvince(location.name);
      updateCaption(location);
      const content = document.createElement('div');
      content.className = 'ges-map-popup';
      const heading = document.createElement('strong');
      heading.textContent = location.name;
      const subline = document.createElement('span');
      subline.textContent = location.city + ' · Afghanistan';
      const link = document.createElement('a');
      link.href = googleMapsUrl(location);
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = 'View location in Google Maps ↗';
      content.append(heading, subline, link);
      infoWindow.setContent(content);
      infoWindow.setPosition(location.coords);
      infoWindow.open({ map });
    }

    locations.forEach((location) => {
      bounds.extend(location.coords);
      markerInstances[location.name] = new AnimatedProvinceMarker(location);
    });

    mapElement._gesGoogleMap = map;
    map.fitBounds(bounds, 48);
    google.maps.event.addListenerOnce(map, 'idle', () => {
      if (map.getZoom() > 6) map.setZoom(6);
    });

    provinceButtons.forEach((button) => {
      button.addEventListener('click', () => {
        const location = locations.find((item) => item.name === button.dataset.province);
        if (location) openLocation(location);
      });
    });

    if (fitButton) {
      fitButton.addEventListener('click', () => {
        infoWindow.close();
        map.fitBounds(bounds, 48);
        google.maps.event.addListenerOnce(map, 'idle', () => {
          if (map.getZoom() > 6) map.setZoom(6);
        });
        clearActiveProvince();
        updateCaption(null);
      });
    }

    window.setTimeout(() => google.maps.event.trigger(map, 'resize'), 150);
    setProviderLabel('Google Maps · all six locations active');
    mapElement.dataset.mapEngine = 'google-maps';
  }

  function loadGoogleMaps() {
    return new Promise((resolve, reject) => {
      if (window.google && window.google.maps && window.google.maps.OverlayView) {
        resolve();
        return;
      }
      const callbackName = 'gesAboutGoogleMapReady';
      const script = document.createElement('script');
      const timeout = window.setTimeout(() => {
        delete window[callbackName];
        reject(new Error('Google Maps API initialization timed out.'));
      }, 12000);
      window[callbackName] = () => {
        window.clearTimeout(timeout);
        resolve();
      };
      script.src = 'https://maps.googleapis.com/maps/api/js?key=' +
        encodeURIComponent(googleMapsApiKey) + '&callback=' + callbackName + '&v=weekly';
      script.async = true;
      script.defer = true;
      script.onerror = () => {
        window.clearTimeout(timeout);
        delete window[callbackName];
        reject(new Error('Unable to load Google Maps JavaScript API.'));
      };
      document.head.appendChild(script);
    });
  }

  function initializeLeafletMap() {
    mapElement.innerHTML = '';
    if (!window.L || !window.L.map) {
      showMapFallback();
      return;
    }

    const map = L.map(mapElement, {
      zoomControl: false,
      scrollWheelZoom: true,
      doubleClickZoom: true,
      touchZoom: true,
      minZoom: 4,
      maxZoom: 14,
      zoomSnap: 0.5,
      zoomDelta: 0.5,
      wheelPxPerZoomLevel: 85,
      tap: true
    });

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap</a> contributors'
    }).addTo(map);

    L.control.zoom({ position: 'bottomright' }).addTo(map);
    L.control.scale({ position: 'bottomleft', metric: true, imperial: false }).addTo(map);

    const markers = {};
    const markerIcon = L.divIcon({
      className: 'ges-map-marker-wrap',
      html: '<span class="ges-map-marker-pulse" aria-hidden="true"><span class="ges-map-marker-core"></span></span>',
      iconSize: [30, 36],
      iconAnchor: [15, 30],
      popupAnchor: [0, -27]
    });

    locations.forEach((location) => {
      const marker = L.marker([location.coords.lat, location.coords.lng], {
        icon: markerIcon,
        title: location.name + ' Province',
        alt: location.name + ' Province coverage marker',
        keyboard: true
      }).addTo(map);

      const popup = document.createElement('div');
      popup.className = 'ges-map-popup';
      const heading = document.createElement('strong');
      heading.textContent = location.name;
      const subline = document.createElement('span');
      subline.textContent = location.city + ' · Afghanistan';
      const link = document.createElement('a');
      link.href = googleMapsUrl(location);
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = 'View location in Google Maps ↗';
      popup.append(heading, subline, link);
      marker.bindPopup(popup);
      marker.on('click', () => {
        map.flyTo([location.coords.lat, location.coords.lng], Math.max(map.getZoom(), 8.5), { duration: 0.65 });
        setActiveProvince(location.name);
        updateCaption(location);
      });
      markers[location.name] = marker;
    });

    const bounds = L.latLngBounds(locations.map((location) => [location.coords.lat, location.coords.lng]));
    const showAll = (animate) => {
      map.invalidateSize();
      map.fitBounds(bounds, { padding: [32, 32], maxZoom: 6, animate: Boolean(animate) });
      clearActiveProvince();
      updateCaption(null);
    };
    showAll(false);

    provinceButtons.forEach((button) => {
      button.addEventListener('click', () => {
        const location = locations.find((item) => item.name === button.dataset.province);
        if (!location || !markers[location.name]) return;
        map.flyTo([location.coords.lat, location.coords.lng], 8.5, { duration: 0.75 });
        markers[location.name].openPopup();
        setActiveProvince(location.name);
        updateCaption(location);
      });
    });

    if (fitButton) fitButton.addEventListener('click', () => showAll(true));

    mapElement._gesLeafletMap = map;
    window.setTimeout(() => map.invalidateSize(), 180);
    window.setTimeout(() => map.invalidateSize(), 650);
    window.addEventListener('resize', () => map.invalidateSize());
    mapElement.dataset.mapEngine = 'leaflet';
    mapElement.dataset.mapInitialized = 'true';
    delete mapElement.dataset.mapInitializing;
    setProviderLabel('Leaflet · OpenStreetMap · all six locations active');
  }

  if (googleMapsApiKey) {
    loadGoogleMaps()
      .then(() => { initializeGoogleMap(); mapElement.dataset.mapInitialized = 'true'; delete mapElement.dataset.mapInitializing; })
      .catch(() => initializeLeafletMap());
  } else {
    initializeLeafletMap();
  }
  }

  document.addEventListener('ges:story-book-page-shown', (event) => {
    const indexes = event.detail && Array.isArray(event.detail.pageIndexes) ? event.detail.pageIndexes : [];
    if (indexes.includes(6)) window.setTimeout(initializeStoryMap, 120);
  });
  window.addEventListener('resize', () => {
    const mapElement = document.getElementById('gesCoverageLeafletMap');
    if (mapElement && mapElement.dataset.mapInitialized === 'true' && mapElement._gesLeafletMap) {
      window.setTimeout(() => mapElement._gesLeafletMap.invalidateSize(), 120);
    }
  });
})();
