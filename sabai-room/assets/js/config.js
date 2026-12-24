/* Sabai Room: the owner's settings. Change these, nothing else.
 * whatsapp — international number, digits only.  line_number — the number the LINE buttons copy (no calls).
 * line     — LINE link (e.g. "https://line.me/ti/p/xxxx"). Empty: no LINE button.
 * prices   — baht, per person: { service: { minutes: price } }. Cards and booking read these. */
window.SABAI = {
  whatsapp: "66985511956",
  line_number: "0985511956",   // WhatsApp and LINE only, no calls
  line: "",
  prices: {
    thai: { 60: 500, 90: 700, 120: 900 },
    oil:  { 60: 600, 90: 850, 120: 1100 },
    foot: { 60: 450, 90: 600 },
    neck: { 60: 500, 90: 700 }
  }
};
