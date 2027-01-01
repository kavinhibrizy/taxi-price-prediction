export default function localMap({ data, parentElement, setTriggerValue }) {
  const svg = parentElement.querySelector("svg");
  const xy = ([lon, lat]) => [(lon + 74.06) * 2400, (40.834 - lat) * 3160];
  svg.innerHTML = data.shore
    .map(
      (ring) =>
        `<polygon points="${ring.map((p) => xy(p).join(",")).join(" ")}" fill="#e2e6df" stroke="#889c98" stroke-width="1"/>`,
    )
    .join("");
  const coords = data.stops.map((p) => p && xy([p[1], p[0]]));
  if (coords.every(Boolean))
    svg.innerHTML += `<path d="M${coords[0]}L${coords[1]}" stroke="#242f39" stroke-width="5" stroke-dasharray="8 6"/>`;
  coords.forEach((p, i) => {
    if (p)
      svg.innerHTML += `<g transform="translate(${p})"><circle r="16" stroke="#182431" stroke-width="3" fill="${i ? "white" : "#ffca38"}"/><text y="6" text-anchor="middle" font-size="17">${i ? "B" : "A"}</text></g>`;
  });
  svg.onclick = (e) => {
    const pos = new DOMPoint(e.clientX, e.clientY).matrixTransform(
      svg.getScreenCTM().inverse(),
    );
    if (pos.x >= 0 && pos.x <= 780 && pos.y >= 0 && pos.y <= 640)
      setTriggerValue("pin", [40.834 - pos.y / 3160, pos.x / 2400 - 74.06]);
  };
  return () => {
    svg.onclick = null;
  };
}
