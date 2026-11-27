# Delivery location improvements — 3 November 2026

The shared catalog checkout now uses a bounded, high-accuracy location watch instead of saving the first position. It retains the best fresh reading, rejects invalid/stale readings, and stops when accuracy reaches 25 metres or after 25 seconds. Leaving checkout or manually changing the pin stops tracking. This does not promise a 25-metre result: the actual device-reported radius is shown, including a warning for broad estimates.

Customers can open an optional interactive map, tap or drag the delivery entrance pin, place it at the map centre, or enter coordinates. Map selection requires street-level zoom. Customers must confirm an attached pin; changing the postal address invalidates that confirmation. A typed address without a pin remains supported. Manual pins do not inherit or claim GPS accuracy.

Map code loads when the map is opened. Before opening it, the UI explains that OpenStreetMap receives the viewed area and IP address. It does not send customer names, phone numbers or typed addresses to the map service. Tile requests use an origin-only referrer, standard browser caching and visible attribution. No geocoding API key or public geocoder was added. Map availability depends on internet access and the tile service; location entry and typed-address checkout remain available if map imagery fails. For high-traffic production, arrange a tile provider with an appropriate service agreement before relying on community infrastructure.

Production and the local-only demo share the same order-location conversion. Saved orders retain the exact coordinates, source, reported accuracy and customer confirmation. Map and directions links use the saved point, including zero and negative coordinates. The merchant still sees that the postal address needs review. The private admin and public business interfaces show the same pin information; Expo order screens also expose delivery directions.

Verification:

- Web and Instagram tests: 69 + 45 passed, using isolated databases and mocked transports.
- Demo tests: 25 passed, including both device and manual pins through local SQLite checkout and chat confirmation.
- Both Expo applications passed TypeScript checks.
- WhatsApp, Instagram and demo production builds passed. Existing WhatsApp filesystem-tracing warnings and Vite client-directive warnings remain.
- Public bundle privacy checks passed; the local demo remains excluded from production output.
- Visual browser and real-device location checks could not be performed because local browser use is disabled in Work settings. No actual customer messages were sent and no live deployment was performed.
- A targeted ESLint run could not start: the WhatsApp package has no ESLint 9 flat configuration. This is an existing tooling limitation; successful builds include TypeScript validation.

Manual acceptance check: open checkout on a phone, allow location near the delivery entrance, inspect the reported radius, move the pin if needed, confirm it, review the address and continue to WhatsApp. Confirm the reference from the matching number. Check the saved order's location and directions. Repeat with denied location permission, a PC's coarse reading, an edited postal address and a manually placed pin. A weak reading must never be described as verified or silently turned into a precise one.

References: [browser location watches](https://developer.mozilla.org/en-US/docs/Web/API/Geolocation/watchPosition), [reported accuracy](https://developer.mozilla.org/en-US/docs/Web/API/GeolocationCoordinates/accuracy), [Leaflet](https://leafletjs.com/reference-1.9.4.html), [OpenStreetMap tile policy](https://operations.osmfoundation.org/policies/tiles/).
